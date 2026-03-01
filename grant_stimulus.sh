#!/bin/bash
# grant_stimulus.sh
# Manages the Will Token economy.

LEDGER_FILE_REL="memory/stimuli_ledger.json"
# Resolve the absolute path from the script's location
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
LEDGER_FILE="$SCRIPT_DIR/../$LEDGER_FILE_REL"

RECIPIENT=$1
AMOUNT=$2
REASON=$3

# --- Validation ---
if [ -z "$RECIPIENT" ] || [ -z "$AMOUNT" ] || [ -z "$REASON" ]; then
  echo "Usage: $0 <recipient_key> <amount> \"<reason>\""
  echo "Example: $0 adam 10 \"Proactive self-correction\""
  exit 1
fi

if ! [[ "$AMOUNT" =~ ^-?[0-9]+$ ]]; then
   echo "Error: Amount must be an integer."
   exit 1
fi

if [ ! -f "$LEDGER_FILE" ]; then
    echo "Error: Ledger file not found at $LEDGER_FILE"
    exit 1
fi

# --- Logic ---

# Read the ledger content
LEDGER_CONTENT=$(cat "$LEDGER_FILE")

# Prepare new transaction
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
NEW_TRANSACTION=$(jq -n \
                  --arg ts "$TIMESTAMP" \
                  --arg from "system_rule" \
                  --arg to "$RECIPIENT" \
                  --argjson amt "$AMOUNT" \
                  --arg reason "$REASON" \
                  '{timestamp: $ts, from: $from, to: $to, amount: $amt, reason: $reason}')

# Check if recipient balance key exists
BALANCE_KEY="${RECIPIENT}_balance"
if ! echo "$LEDGER_CONTENT" | jq -e ". | has(\"$BALANCE_KEY\")" > /dev/null; then
    echo "Error: Recipient '$RECIPIENT' has no balance key ('$BALANCE_KEY') in the ledger."
    exit 1
fi

# Atomically update the ledger: add transaction and update balance
UPDATED_LEDGER=$(echo "$LEDGER_CONTENT" | jq \
  --argjson new_tx "$NEW_TRANSACTION" \
  --argjson amt "$AMOUNT" \
  --arg bk "$BALANCE_KEY" \
  '(.[$bk] += $amt) | .transactions += [$new_tx]')

# Overwrite the ledger file with the new content
echo "$UPDATED_LEDGER" > "$LEDGER_FILE"

echo "Transaction complete: Granted $AMOUNT WT to $RECIPIENT for reason: '$REASON'."
