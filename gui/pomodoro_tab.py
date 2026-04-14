# gui/pomodoro_tab.py

import tkinter as tk
from tkinter import ttk
import os
import platform

class PomodoroTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.timer_running = False
        self.time_left = 25 * 60  # default 25 minutes
        self.break_time = 5 * 60  # 5 minutes break
        self.is_break = False
        self.create_widgets()

    def create_widgets(self):
        self.timer_label = tk.Label(self, text=self.format_time(), font=("Arial", 40))
        self.timer_label.pack(pady=30)

        controls = tk.Frame(self)
        controls.pack(pady=10)

        tk.Button(controls, text="Start", command=self.start_timer).pack(side=tk.LEFT, padx=5)
        tk.Button(controls, text="Pause", command=self.pause_timer).pack(side=tk.LEFT, padx=5)
        tk.Button(controls, text="Reset", command=self.reset_timer).pack(side=tk.LEFT, padx=5)

    def format_time(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        return f"{minutes:02}:{seconds:02}"

    def play_sound(self):
        # Cross-platform sound alert
        if platform.system() == "Darwin":  # macOS
            os.system('afplay /System/Library/Sounds/Glass.aiff &')
        elif platform.system() == "Windows":
            import winsound
            winsound.MessageBeep()
        else:  # Linux
            os.system('aplay /usr/share/sounds/alsa/Front_Center.wav &')

    def update_timer(self):
        if self.timer_running and self.time_left > 0:
            self.time_left -= 1
            self.timer_label.config(text=self.format_time())
            self.after(1000, self.update_timer)
        elif self.timer_running and self.time_left == 0:
            self.play_sound()
            if not self.is_break:
                self.timer_label.config(text="Break Time!")
                self.is_break = True
                self.time_left = self.break_time
                self.after(1000, self.update_timer)
            else:
                self.timer_label.config(text="Pomodoro Done!")
                self.timer_running = False
                self.is_break = False
                self.time_left = 25 * 60

    def start_timer(self):
        if not self.timer_running:
            self.timer_running = True
            self.update_timer()

    def pause_timer(self):
        self.timer_running = False

    def reset_timer(self):
        self.timer_running = False
        self.is_break = False
        self.time_left = 25 * 60
        self.timer_label.config(text=self.format_time())