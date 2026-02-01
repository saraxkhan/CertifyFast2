#!/bin/bash

cd "$(dirname "$0")"

# Ensure ignored files are respected
git config advice.addIgnoredFile false

# Check for real changes only
if [[ -n $(git status --porcelain --untracked-files=no) ]]; then
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    git add .
    git commit -m "Auto commit: CertifyFast update @ $TIMESTAMP"
    git push origin main
    echo "✅ Auto-pushed at $TIMESTAMP"
else
    echo "ℹ️ No source changes to commit"
fi
