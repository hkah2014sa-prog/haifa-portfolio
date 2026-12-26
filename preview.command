#!/bin/bash
# Mac: double-click to build the site and open it in the browser.
cd "$(dirname "$0")" && python3 build.py --serve
echo; read -r -p "Press Enter to close"
