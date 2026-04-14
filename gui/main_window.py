import tkinter as tk
from tkinter import ttk
from gui.todo_tab import TodoTab
from gui.subject_tab import SubjectTab
from gui.flashcard_tab import FlashcardTab
from gui.pomodoro_tab import PomodoroTab
from gui.schedule_tab import ScheduleTab
from gui.dashboard_tab import DashboardTab
from gui.goal_tab import GoalTab
from gui.theme import ThemeSwitcher

class MainWindow:
    def __init__(self, root):
        self.root = root
        self.theme_switcher = ThemeSwitcher(self.root)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)

        self.tabs = {
            "To-Do": TodoTab(self.notebook),
            "Subjects": SubjectTab(self.notebook),
            "Flashcards": FlashcardTab(self.notebook),
            "Pomodoro": PomodoroTab(self.notebook),
            "Schedule": ScheduleTab(self.notebook),
            "Dashboard": DashboardTab(self.notebook),
            "Goals": GoalTab(self.notebook),
        }
        for name, tab in self.tabs.items():
            self.notebook.add(tab, text=name)

        # Theme switcher button
        btn = ttk.Button(self.root, text="Switch Theme", command=self.theme_switcher.toggle_theme)
        btn.pack(side="bottom", pady=5)
