#!/bin/bash

# Folder Cleaner Scheduler Service Installer for macOS
# This script installs the folder cleaner scheduler as a launchd service

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_NAME="com.aragaoi.folder-cleaner-scheduler"
PLIST_FILE="$SCRIPT_DIR/launchd/${SERVICE_NAME}.plist"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"

echo "🚀 Installing Folder Cleaner Scheduler Service for macOS..."

# Check if plist file exists
if [[ ! -f "$PLIST_FILE" ]]; then
    echo "❌ Service plist file not found: $PLIST_FILE"
    exit 1
fi

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$LAUNCH_AGENTS_DIR"

# Install the Python package
echo "📦 Installing Python package..."
cd "$SCRIPT_DIR"
pip3 install -e .

# Create symlink for the scheduler script
echo "🔗 Creating scheduler script symlink..."
sudo ln -sf "$(pip3 show folder-cleaner | grep Location | cut -d' ' -f2)/folder_cleaner_scheduler.py" /usr/local/bin/folder-cleaner-scheduler
sudo chmod +x /usr/local/bin/folder-cleaner-scheduler

# Copy plist file to LaunchAgents
echo "📋 Copying service plist to LaunchAgents..."
cp "$PLIST_FILE" "$LAUNCH_AGENTS_DIR/"

# Update username in plist file
echo "👤 Updating username in service file..."
sed -i '' "s/aragaoi/$USER/g" "$LAUNCH_AGENTS_DIR/${SERVICE_NAME}.plist"

# Load the service
echo "🔄 Loading the service..."
launchctl load "$LAUNCH_AGENTS_DIR/${SERVICE_NAME}.plist"

# Start the service
echo "🚀 Starting the service..."
launchctl start "$SERVICE_NAME"

echo ""
echo "🎉 Service installed successfully!"
echo "📋 Service status: launchctl list | grep $SERVICE_NAME"
echo "🔄 Restart service: launchctl restart $SERVICE_NAME"
echo "⏹️  Stop service: launchctl stop $SERVICE_NAME"
echo "📝 Logs are available at: /var/log/folder-cleaner-scheduler.log"
echo "📁 Configuration should be at: ~/.folder_cleaner_config.json"
echo ""
echo "💡 To customize the schedule, edit the service file or modify the scheduler script."
echo "💡 The service will automatically start on login and restart if it crashes."
