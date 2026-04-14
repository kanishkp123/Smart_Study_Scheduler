# Smart Study Scheduler

Smart Study Scheduler is a desktop productivity application for planning study sessions, tracking completion, and reinforcing learning through spaced repetition.

## Overview

The app is built with Python and Tkinter and provides a calendar-driven workflow where you can:
- create and manage study tasks,
- prioritize and schedule work by date,
- run Pomodoro sessions tied to selected tasks, and
- review repeatable tasks using an SM-2 style spaced repetition flow.

## Core Features

- Calendar-based task planning
- Task CRUD workflow (add, edit, complete, delete)
- Priority levels (High, Medium, Low)
- Study duration tracking (minutes per task)
- Spaced repetition support for repeatable tasks
- Recall-quality rating (0-5) to schedule next review date
- “Due reviews” view for tasks ready to be reviewed
- Built-in Pomodoro timer with pause/reset support
- Desktop notifications for period transitions
- Live study statistics (total tasks, completed tasks, total hours, reviews due)

## Tech Stack

- Python 3
- Tkinter / ttk (desktop UI)
- `tkcalendar` (calendar widget)
- `plyer` (desktop notifications)
- `matplotlib` (available in dependencies for visualization workflows)
- JSON file persistence (`study_tasks.json`)

## Project Structure

```text
Smart_Study_Scheduler/
├── main.py                  # Main desktop application entry point
├── requirements.txt         # Python dependencies
├── setup.py                 # py2app build configuration (macOS packaging)
├── study_tasks.json         # Local task data store
├── assets/                  # Static assets
├── gui/                     # UI-related modules/resources
├── logic/                   # Domain logic modules
├── plugins/                 # Extension/plugin experiments
└── styles/                  # Styling assets
```

## Getting Started

### 1) Clone the repository

```zsh
git clone https://github.com/kanishkp123/Smart_Study_Scheduler.git
cd Smart_Study_Scheduler
```

### 2) Create and activate a virtual environment (recommended)

```zsh
python3 -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies

```zsh
pip install -r requirements.txt
```

### 4) Run the application

```zsh
python main.py
```

## Usage Flow

1. Select a date in the calendar.
2. Add a study task with title, duration, priority, and optional spaced repetition.
3. Use the task list to edit, complete, delete, or review tasks.
4. Start a Pomodoro session for the selected task.
5. For repeatable tasks, submit recall quality to generate the next review date.

## Data & Persistence

- Tasks are stored locally in `study_tasks.json`.
- No external database setup is required for local use.

## Building a macOS App Bundle (Optional)

`setup.py` includes a `py2app` configuration for packaging.

```zsh
pip install py2app
python setup.py py2app
```

## Troubleshooting

- **`ModuleNotFoundError` for `tkcalendar` or `plyer`**  
  Reinstall dependencies with `pip install -r requirements.txt`.
- **Notifications not appearing**  
  Ensure notification permissions are enabled for your terminal/python runtime.
- **Tkinter launch issues**  
  Verify your Python installation includes Tk support.

## Contributing

Contributions are welcome. For meaningful changes:
- create a feature branch,
- keep commits focused and descriptive, and
- open a pull request with clear testing notes.

## License

This project is provided under the MIT License.
