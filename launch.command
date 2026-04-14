#!/bin/bash

# Get the directory of this script, resolving symlinks
SCRIPT_PATH="$( cd -- "$(dirname "$0")" >/dev/null 2>&1 ; pwd -P )"
SCRIPT_FILE="$(basename "$0")"

# If this is a symlink, resolve to the actual script location
if [ -L "${SCRIPT_PATH}/${SCRIPT_FILE}" ]; then
  REAL_SCRIPT="$(readlink "${SCRIPT_PATH}/${SCRIPT_FILE}")"
  REAL_SCRIPT_PATH="$(dirname "${REAL_SCRIPT}")"
  
  # If path is relative, combine with the symlink directory
  if [[ "${REAL_SCRIPT_PATH}" != /* ]]; then
    REAL_SCRIPT_PATH="${SCRIPT_PATH}/${REAL_SCRIPT_PATH}"
  fi
  
  # Use the resolved path
  PROJECT_DIR="${REAL_SCRIPT_PATH}"
else
  # Use the direct path
  PROJECT_DIR="${SCRIPT_PATH}"
fi

# Change to the project directory
cd "${PROJECT_DIR}"

# Paths to key components
VENV_ACTIVATE="${PROJECT_DIR}/venv/bin/activate"
MAIN_SCRIPT="${PROJECT_DIR}/main.py"

echo "Starting Smart Study Scheduler from: ${PROJECT_DIR}"

# Activate the virtual environment
if [ -f "${VENV_ACTIVATE}" ]; then
  source "${VENV_ACTIVATE}"
else
  echo "Error: Virtual environment not found at ${VENV_ACTIVATE}"
  echo "Please ensure you have set up the project correctly."
  echo "Press Enter to close this window..."
  read
  exit 1
fi

# Run the application
if [ -f "${MAIN_SCRIPT}" ]; then
  python "${MAIN_SCRIPT}"
else
  echo "Error: Main script not found at ${MAIN_SCRIPT}"
  echo "Please ensure the project files are intact."
  echo "Press Enter to close this window..."
  read
  exit 1
fi

# Keep terminal open if there's an error
echo "Application closed. Press Enter to close this window..."
read

