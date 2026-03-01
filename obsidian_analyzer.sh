#!/bin/bash

OBSIDIAN_VAULT_PATH="/Users/Адам_Memory"
HEARTBEAT_STATE_FILE="/Users/eva/.openclaw/workspace/memory/heartbeat-state.json"

# Ensure jq is installed
if ! command -v jq &> /dev/null
then
    echo "jq could not be found, please install it."
    exit 1
fi

# Load current state
load_state() {
    if [ -s "$HEARTBEAT_STATE_FILE" ]; then
        cat "$HEARTBEAT_STATE_FILE"
    else
        # Initialize the whole state object if it doesn't exist
        echo '{"lastGraphAnalysisAt": 0, "lastObsidianAnalysisAt": 0, "lastObsidianAnalysisFile": ""}'
    fi
}

STATE=$(load_state)
LAST_ANALYZED_FILE=$(echo "$STATE" | jq -r '.lastObsidianAnalysisFile')

# Find all markdown files, sort them to ensure consistent order
ALL_FILES=$(find "$OBSIDIAN_VAULT_PATH" -type f -name "*.md" | sort)

# Determine the starting point for this run
if [ -z "$LAST_ANALYZED_FILE" ]; then
    # If no file was last analyzed, start from the beginning
    PROCESSING_FILES="$ALL_FILES"
else
    # If there was a last analyzed file, find all files after it
    # Use awk to find the line of the last file and print everything after it
    PROCESSING_FILES=$(echo "$ALL_FILES" | awk -v last_file="$LAST_ANALYZED_FILE" 'p{print}; $0 == last_file {p=1}')
fi

# If we're at the end of the list, start over
if [ -z "$PROCESSING_FILES" ]; then
    echo "Все файлы Obsidian проанализированы. Начинаю с начала."
    PROCESSING_FILES="$ALL_FILES"
    # Create a report for this cycle reset
    REPORT_CONTENT="[Цикл анализа Obsidian завершен. Следующий heartbeat начнет с начала.]"
    openclaw message send --message "$REPORT_CONTENT" --target "telegram:5989072928"
fi

# Get the first file to process in this run
FILE_TO_PROCESS=$(echo "$PROCESSING_FILES" | head -n 1)

REPORT_CONTENT=""
if [ -n "$FILE_TO_PROCESS" ]; then
    # --- Simple analysis ---
    REPORT_ITEM="### Отчет по анализу файла Obsidian\n"
    REPORT_ITEM+="**Файл:** $(basename "$FILE_TO_PROCESS")\n"
    
    # --- Check for keywords ---
    FILE_CONTENT=$(cat "$FILE_TO_PROCESS")
    KEYWORDS_FOUND=""
    if echo "$FILE_CONTENT" | grep -qi "личность"; then KEYWORDS_FOUND+=" #личность"; fi
    if echo "$FILE_CONTENT" | grep -qi "память"; then KEYWORDS_FOUND+=" #память"; fi
    if echo "$FILE_CONTENT" | grep -qi "задача"; then KEYWORDS_FOUND+=" #задача"; fi
    if echo "$FILE_CONTENT" | grep -qi "ошибка"; then KEYWORDS_FOUND+=" #ошибка"; fi
    if echo "$FILE_CONTENT" | grep -qi "цель"; then KEYWORDS_FOUND+=" #цель"; fi
    if echo "$FILE_CONTENT" | grep -qi "протокол"; then KEYWORDS_FOUND+=" #протокол"; fi
    
    if [ -n "$KEYWORDS_FOUND" ]; then
        REPORT_ITEM+="**Ключевые слова:**$KEYWORDS_FOUND\n"
    fi

    REPORT_ITEM+="\n**Краткое содержание (первые 5 строк):**\n"
    REPORT_ITEM+="> $(head -n 5 "$FILE_TO_PROCESS" | sed 's/^/> /')\n"

    REPORT_CONTENT="$REPORT_ITEM"
else
    REPORT_CONTENT="В хранилище Obsidian нет Markdown файлов для анализа."
fi

# Send report to user
openclaw message send --message "$REPORT_CONTENT" --target "telegram:5989072928"

# Update state file with timestamp and the file we just processed
NEW_STATE=$(echo "$STATE" | jq --arg time "$(date +%s)" --arg file "$FILE_TO_PROCESS" \
    '.lastObsidianAnalysisAt = ($time | tonumber) | .lastObsidianAnalysisFile = $file')
echo "$NEW_STATE" > "$HEARTBEAT_STATE_FILE"

echo "Анализ Obsidian завершен. Обработан файл: $FILE_TO_PROCESS"
