# querier.py
# Phase 2: Query the vector index.

import sys
from sentence_transformers import SentenceTransformer
import zvec

# --- CONFIGURATION ---
ZVEC_DB_PATH = './zvec_db'
MODEL_NAME = 'all-MiniLM-L6-v2' # Must be the same model used for indexing
TOP_K = 3 # Number of top results to retrieve

def main(query_text):
    print(f"Executing query: '{query_text}'")

    # 1. Load the embedding model
    print(f"Loading model: {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)
    print("Model loaded.")

    # 2. Open the existing zvec collection
    try:
        # Note: We use zvec.open() here, NOT create_and_open()
        collection = zvec.open(path=ZVEC_DB_PATH)
        print(f"Successfully opened database at {ZVEC_DB_PATH}")
    except ValueError as e:
        print(f"Error opening database: {e}")
        print("Please ensure you have run the indexer.py script first.")
        return

    # 3. Generate an embedding for the query
    print("Generating embedding for the query...")
    query_vector = model.encode(query_text)
    
    # 4. Perform the vector search
    print(f"Searching for top {TOP_K} similar documents...")
    results = collection.query(
        zvec.VectorQuery("embedding", vector=query_vector),
        topk=TOP_K
    )

    # 5. Display the results
    if not results:
        print("No results found.")
        return

    print("\\n--- Search Results ---")
    for i, result in enumerate(results):
        print(f"\\n--- Result {i+1} (Score: {result.score:.4f}) ---")
        print(f"Source File: {result.fields['source_file']}")
        print(f"Text Chunk:\\n---\\n{result.fields['text_chunk']}\\n---")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python querier.py \\\"<your query text>\\\"")
    else:
        query = sys.argv[1]
        main(query)
