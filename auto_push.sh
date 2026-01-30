#!/bin/bash
# Auto-commit & push everything in CertifyFast every 5 minutes

# Go to your repo folder
cd /workspaces/CertifyFast

while true; do
    # Stage all changes
    git add .

    # Commit with timestamp if there are changes
    if ! git diff --cached --quiet; then
        git commit -m "Auto commit: $(date +"%Y-%m-%d %H:%M:%S")"
        git push origin main
        echo "Changes pushed at $(date)"
    fi

    # Wait 5 minutes
    sleep 300
done
Y
Y

