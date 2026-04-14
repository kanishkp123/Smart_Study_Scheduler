#!/bin/bash

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Change to the project directory
cd "$DIR"

# Activate the virtual environment
source venv/bin/activate

# Install py2app if needed
pip install py2app pillow

# Clean any previous builds
rm -rf build dist

# Build the application
python setup.py py2app

# Copy the app to the Desktop for easy access
cp -r dist/Smart\ Study\ Scheduler.app ~/Desktop/

echo "Smart Study Scheduler.app has been created and copied to your Desktop!"
echo "Press Enter to close this window..."
read

