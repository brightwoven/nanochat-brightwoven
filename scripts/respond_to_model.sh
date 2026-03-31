#!/bin/bash
# Respond to the model during training pause
# Usage: ./scripts/respond_to_model.sh "Your message here"
#        OR: ./scripts/respond_to_model.sh (will open editor)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

cd "$PROJECT_DIR"

RESPONSE_FILE="collaborative_journals/shared/training_response.txt"

# Create directory if it doesn't exist
mkdir -p "$(dirname "$RESPONSE_FILE")"

if [ -z "$1" ]; then
    # No argument provided - open editor
    echo "💬 Writing response to model..."
    echo "   (The model will see this in its next self-play cycle)"
    echo ""
    
    # Use $EDITOR if set, otherwise try common editors
    if [ -n "$EDITOR" ]; then
        $EDITOR "$RESPONSE_FILE"
    elif command -v nano &> /dev/null; then
        nano "$RESPONSE_FILE"
    elif command -v vim &> /dev/null; then
        vim "$RESPONSE_FILE"
    elif command -v vi &> /dev/null; then
        vi "$RESPONSE_FILE"
    else
        echo "❌ No editor found. Please provide message as argument:"
        echo "   ./scripts/respond_to_model.sh \"Your message here\""
        exit 1
    fi
else
    # Argument provided - write directly
    echo "$1" > "$RESPONSE_FILE"
    echo "✅ Response written to: $RESPONSE_FILE"
    echo ""
    echo "Your response:"
    echo "---"
    echo "$1"
    echo "---"
    echo ""
    echo "The model will see this in its next self-play cycle."
    echo "To continue training, create: /tmp/nanochat_continue"
fi

echo ""
echo "📝 Note: After writing your response, create /tmp/nanochat_continue to resume training:"
echo "   touch /tmp/nanochat_continue"

