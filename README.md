# Smart Study Scheduler

Smart Study Scheduler is a desktop app to help you organize your study life. It includes to-do lists, flashcards with spaced repetition, a Pomodoro timer, reminders, goals, and more.

## Features

- To-Do list: add, edit, delete, and mark tasks as complete
- Organize tasks and flashcards by subject
- Spaced repetition flashcards (SM2 algorithm) and active recall
- Pomodoro timer (25/5 min) with sound alert
- Daily desktop notifications for reminders
- Weekly calendar view for planning
- Progress dashboard with charts
- Goal setting (by task or time)
- Automatic rescheduling of missed tasks
- Search across tasks, flashcards, and subjects
- Flashcard import/export (CSV)
- Light/Dark theme switcher
- PIN lock screen for security
- Subject color customization
- Data export and backup
- Plugin system for extensions

## Getting Started (macOS, zsh)

1. Clone this repository:
    ```zsh
    git clone <your-repo-url>
    cd Smart_Study_Scheduler
    ```

2. Install the requirements:
    ```zsh
    pip install -r requirements.txt
    pip install tkcalendar
    ```

3. Run the app:
    ```zsh
    python main.py
    ```

4. Default PIN: `1234` (you can change it in the app)

## Project Structure

```
Smart_Study_Scheduler/
├── main.py
├── requirements.txt
├── README.md
├── assets/
├── data/
├── db/
├── gui/
├── logic/
├── plugins/
└── styles/
```

## Sample Data
- Add tasks, flashcards, and subjects using the app UI.
- Import flashcards from CSV in the Flashcards tab.

## Notes
- All data is stored locally in `data/scheduler.db` (or `study_tasks.json` for the simple version).
- For notifications, install `plyer`.
- For charts, install `matplotlib`.
- For the calendar, install `tkcalendar`.
- The app is tested on macOS, but should also work on Windows and Linux.

## License
MIT – free for personal and educational use.

## Tech Stack
- **Programming Language:** Python 3
- **GUI Framework:** Tkinter (for the desktop graphical user interface)
- **Database:** SQLite (for persistent local data storage, see `data/scheduler.db`)
- **Charting/Visualization:** Matplotlib (for progress and dashboard charts)
- **Calendar Widget:** tkcalendar (for date selection in the UI)
- **Notifications:** Plyer (for cross-platform desktop notifications)
- **Other:**
  - JSON (for simple data storage, e.g., `study_tasks.json`)
  - Standard Python libraries (os, datetime, etc.)

---

Made for students and lifelong learners. Happy studying!
