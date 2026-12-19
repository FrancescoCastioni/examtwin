#!/bin/sh
# Double-click to start examtwin (Mac; on Linux run it from the file manager or a terminal).
# It starts the local server and opens the page in your browser. Keep this window open; close it to stop.
cd "$(dirname "$0")" || exit 1
# "works" = it runs, not just exists (stubs that only offer to install Python are skipped)
works() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 10))' >/dev/null 2>&1; }
if works python3; then exec python3 serve.py --open
elif works python; then exec python serve.py --open
else echo "Python is not installed. Get Python 3.10 or newer from https://www.python.org/downloads/"; read -r _
fi
