# gui/schedule_tab.py

import tkinter as tk
from tkinter import ttk
from tkinter import simpledialog
from db.database import get_connection
import datetime

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

class ScheduleTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.create_widgets()
        self.load_schedule()

    def create_widgets(self):
        self.schedule_table = ttk.Treeview(self, columns=DAYS, show="headings")
        for day in DAYS:
            self.schedule_table.heading(day, text=day)
            self.schedule_table.column(day, width=100, anchor="center")
        self.schedule_table.pack(expand=True, fill="both", padx=10, pady=10)

        self.schedule_table.bind("<Double-1>", self.edit_cell)

    def load_schedule(self):
        self.schedule_table.delete(*self.schedule_table.get_children())
        self.rows = [[] for _ in range(12)]  # 12 hourly slots from 8AM to 8PM

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM schedule")
        data = cursor.fetchall()
        for hour in range(8, 20):  # 8AM to 8PM
            row = []
            for day in DAYS:
                content = next((item[3] for item in data if item[1] == day and item[2] == hour), "")
                row.append(content)
            self.schedule_table.insert("", "end", values=row)
        conn.close()

    def edit_cell(self, event):
        item = self.schedule_table.identify_row(event.y)
        column = self.schedule_table.identify_column(event.x)
        if not item or not column:
            return

        col_index = int(column[1:]) - 1
        row_index = self.schedule_table.index(item)
        day = DAYS[col_index]
        hour = 8 + row_index

        current_value = self.schedule_table.item(item, "values")[col_index]
        new_value = simpledialog.askstring("Edit Task", f"Task on {day} at {hour}:00", initialvalue=current_value)

        if new_value is not None:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("REPLACE INTO schedule(day, hour, task) VALUES (?, ?, ?)", (day, hour, new_value))
            conn.commit()
            conn.close()
            self.load_schedule()