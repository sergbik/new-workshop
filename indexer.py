import os
import hashlib
import shutil
import nltk
from nltk.tokenize import sent_tokenize
from sentence_transformers import SentenceTransformer
import zvec
import sys

# --- CONFIGURATION ---
ZVEC_DB_PATH = './zvec_db'
MODEL_NAME = 'all-MiniLM-L6-v2'

def chunk_text(text, chunk_size=512):
    """Splits text into semantic chunks based on sentences."""
    sentences = sent_tokenize(text)
    
    chunks = []
    current_chunk = ""
    for sentence in sentences:
        if len(current_chunk) + len(sentence) + 1 > chunk_size:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence
        else:
            if current_chunk:
                current_chunk += " " + sentence
            else:
                current_chunk = sentence
    
    if current_chunk:
        chunks.append(current_chunk.strip())
        
    return chunks

def main():
    # Manual argument parsing to avoid argparse issues with Cyrillic
    path_arg = None
    clean_arg = False
    if '--path' in sys.argv:
        try:
            path_index = sys.argv.index('--path') + 1
            if path_index < len(sys.argv):
                path_arg = sys.argv[path_index]
        except (ValueError, IndexError):
            pass 
    if '--clean' in sys.argv:
        clean_arg = True

    # Download necessary NLTK data
    print("Downloading NLTK data (if necessary)...")
    nltk.download('punkt', quiet=True)
    nltk.download('punkt_tab', quiet=True)
    print("NLTK data is ready.")

    print("Starting the indexing process...")

    if clean_arg:
        if os.path.exists(ZVEC_DB_PATH):
            print(f"Database path {ZVEC_DB_PATH} already exists. Deleting for a fresh start.")
            shutil.rmtree(ZVEC_DB_PATH)

    print(f"Loading model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)
    print("Model loaded.")

    # Logic to either open an existing DB or create a new one
    if os.path.exists(ZVEC_DB_PATH):
        print(f"Opening existing database at {ZVEC_DB_PATH}...")
        collection = zvec.open(path=ZVEC_DB_PATH)
        print("Database opened.")
    else:
        print(f"Creating new database at {ZVEC_DB_PATH}...")
        schema = zvec.CollectionSchema(
            name="knowledge_base",
            vectors=zvec.VectorSchema("embedding", zvec.DataType.VECTOR_FP32, model.get_sentence_embedding_dimension()),
            fields=[
                zvec.FieldSchema("source_file", zvec.DataType.STRING),
                zvec.FieldSchema("text_chunk", zvec.DataType.STRING)
            ]
        )
        print("Schema defined.")
        collection = zvec.create_and_open(path=ZVEC_DB_PATH, schema=schema)
        print(f"Database created at {ZVEC_DB_PATH}")


    docs_to_insert = []
    
    if path_arg:
        print(f"Scanning provided path: {path_arg}...")
        files_to_index = []
        if os.path.isdir(path_arg):
            # Path is a directory, scan it
            print("Path is a directory, listing contents...")
            try:
                for filename in os.listdir(path_arg):
                    if filename.endswith('.md'):
                        full_path = os.path.join(path_arg, filename)
                        if os.path.isfile(full_path):
                            files_to_index.append(full_path)
            except Exception as e:
                print(f"Error listing files in directory {path_arg}: {e}")
        elif os.path.isfile(path_arg):
            # Path is a single file
            print("Path is a file.")
            if path_arg.endswith('.md'):
                files_to_index.append(path_arg)
        else:
            print(f"Warning: Provided path is not a valid file or directory: {path_arg}")
        
        print(f"Final list of files to index: {files_to_index}")
    else:
        print("No path provided, using default core file list...")
        files_to_index = [
            '/Users/eva/.openclaw/workspace/MEMORY.md',
            '/Users/Адам_Memory/SOUL.md',
            '/Users/Адам_Memory/Карта Знаний Адама.md',
            '/Users/Адам_Memory/Входящие/Архитектура Среднесрочной Памяти (Нейронный Процессор).md',
            '/Users/Адам_Memory/Входящие/Теория Интеграции (Ответ Сергея).md',
            '/Users/Адам_Memory/Входящие/Когнитивный Цикл (Алгоритм Памяти).md'
        ]

    for file_path in files_to_index:
        if os.path.exists(file_path) and os.path.isfile(file_path):
            print(f"Processing file: {file_path}")
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                chunks = chunk_text(content)
                if not chunks:
                    print(f"Warning: File is empty or could not be chunked, skipping: {file_path}")
                    continue
                
                print(f"Split file into {len(chunks)} chunks.")
                embeddings = model.encode(chunks, show_progress_bar=False)

                for i, chunk in enumerate(chunks):
                    id_string = f"{file_path}-{i}"
                    doc_id = hashlib.md5(id_string.encode()).hexdigest()
                    doc = zvec.Doc(
                        id=doc_id, 
                        vectors={"embedding": embeddings[i]},
                        fields={"source_file": file_path, "text_chunk": chunk}
                    )
                    docs_to_insert.append(doc)
            except Exception as e:
                print(f"Error processing file {file_path}: {e}")
        else:
            print(f"Warning: Path is not a valid file, skipping: {file_path}")

    if docs_to_insert:
        print(f"Upserting {len(docs_to_insert)} documents into the database...")
        collection.upsert(docs_to_insert)
        print("Upsert complete.")

    print("Indexing process finished successfully!")

if __name__ == "__main__":
    main()
