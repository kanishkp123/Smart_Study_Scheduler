import tkinter as tk
from tkinter import ttk
from db.database import get_connection
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DashboardTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.canvas_frame = ttk.Frame(self)
        self.canvas_frame.pack(fill="both", expand=True)
        self.refresh_button = ttk.Button(self, text="Refresh Progress", command=self.load_progress)
        self.refresh_button.pack(pady=10)
        self.load_progress()

    def load_progress(self):
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT completed, created_at FROM tasks")
        task_data = c.fetchall()
        date_count = defaultdict(int)
        for completed, created_at in task_data:
            if completed:
                created_day = created_at.split("T")[0] if "T" in created_at else created_at
                date_count[created_day] += 1
        dates = sorted(date_count.keys())
        values = [date_count[d] for d in dates]
        if not dates:
            label = ttk.Label(self.canvas_frame, text="No completed tasks to display.")
            label.pack()
            conn.close()
            return
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.bar(dates, values, color="skyblue")
        ax.set_title("Tasks Completed Per Day")
        ax.set_xlabel("Date")
        ax.set_ylabel("Tasks")
        ax.tick_params(axis='x', rotation=45)
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)
        conn.close()
