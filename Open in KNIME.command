#!/bin/bash
# Double-click in Finder to open KNIME with this repo as the workspace.
# Quit KNIME first if it is already running.

REPO="$(cd "$(dirname "$0")" && pwd)"

# Use the newest KNIME installed in /Applications or ~/Applications
APP="$(ls -d /Applications/KNIME*.app ~/Applications/KNIME*.app 2>/dev/null | sort -V | tail -1)"

if [ -z "$APP" ]; then
  osascript -e 'display alert "KNIME not found" message "Install KNIME in the Applications folder."'
  exit 1
fi

if pgrep -f "$APP/Contents/MacOS/knime" >/dev/null; then
  osascript -e 'display alert "KNIME is already running" message "Quit KNIME (⌘Q) and double-click this file again."'
  exit 1
fi

open "$APP" --args -data "$REPO"
echo "KNIME launched with workspace: $REPO  (you can close this window)"
exit 0
