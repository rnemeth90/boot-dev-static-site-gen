#!/bin/bash

python3 src/main.py

# Kill any existing server on port 8888
if lsof -ti:8888 > /dev/null 2>&1; then
    echo "Killing existing server on port 8888..."
    lsof -ti:8888 | xargs kill -9 2>/dev/null || true
    sleep 1
fi

cd docs && python3 -m http.server 8888
