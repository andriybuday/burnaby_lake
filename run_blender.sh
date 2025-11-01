#!/bin/bash

# Path to Blender application on macOS
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"

# Path to the Python script
SCRIPT_PATH="$(pwd)/svg_to_stl.py"

# Run Blender in background mode with Python script
"$BLENDER" --background --python "$SCRIPT_PATH"

# Check if the STL file was created
if [ -f "burnaby_lake_3D.stl" ]; then
    echo "Successfully created burnaby_lake_3D.stl"
else
    echo "Failed to create STL file"
    exit 1
fi