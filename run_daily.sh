#!/bin/bash
# Example script for automated daily email processing
# Add to crontab for scheduled runs

# Change to script directory
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Set log file with timestamp
LOG_FILE="logs/processing_$(date +%Y%m%d_%H%M%S).log"
mkdir -p logs

# Run email processing
echo "==================================" >> "$LOG_FILE"
echo "Starting email processing at $(date)" >> "$LOG_FILE"
echo "==================================" >> "$LOG_FILE"

python main.py process \
    --max-emails 50 \
    --mark-read \
    --output "logs/results_$(date +%Y%m%d_%H%M%S).json" \
    >> "$LOG_FILE" 2>&1

EXIT_CODE=$?

echo "==================================" >> "$LOG_FILE"
echo "Completed at $(date) with exit code $EXIT_CODE" >> "$LOG_FILE"
echo "==================================" >> "$LOG_FILE"

# Optional: Send notification on error
if [ $EXIT_CODE -ne 0 ]; then
    echo "Email processing failed. Check $LOG_FILE for details."
    # Uncomment to send notification:
    # mail -s "Gmail AI Assistant Error" your-email@example.com < "$LOG_FILE"
fi

exit $EXIT_CODE

