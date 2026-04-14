# gui/todo_tab.py

import tkinter as tk
from tkinter import ttk, messagebox
from db.database import get_connection

class TodoTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.create_widgets()
        self.load_tasks()

    def create_widgets(self):
        self.task_entry = tk.Entry(self, width=50)
        self.task_entry.grid(row=0, column=0, padx=10, pady=10)

        self.add_btn = tk.Button(self, text="Add Task", command=self.add_task)
        self.add_btn.grid(row=0, column=1, padx=5)

        self.task_listbox = tk.Listbox(self, width=80)
        self.task_listbox.grid(row=1, column=0, columnspan=2, padx=10, pady=10)
        self.task_listbox.bind('<Double-Button-1>', self.toggle_complete)

        self.delete_btn = tk.Button(self, text="Delete Task", command=self.delete_task)
        self.delete_btn.grid(row=2, column=0, columnspan=2, pady=5)

    def load_tasks(self):
        self.task_listbox.delete(0, tk.END)
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, completed FROM tasks ORDER BY completed, id")
        self.tasks = cursor.fetchall()
        for task in self.tasks:
            title = task[1] + (" ✅" if task[2] else "")
            self.task_listbox.insert(tk.END, title)
        conn.close()

    def add_task(self):
        title = self.task_entry.get().strip()
        if not title:
            messagebox.showwarning("Input Error", "Task title cannot be empty.")
            return
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        conn.commit()
        conn.close()
        self.task_entry.delete(0, tk.END)
        self.load_tasks()

    def toggle_complete(self, event):
        selection = self.task_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        task_id, _, completed = self.tasks[index]
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET completed = ? WHERE id = ?", (0 if completed else 1, task_id))
        conn.commit()
        conn.close()
        self.load_tasks()

    def delete_task(self):
        selection = self.task_listbox.curselection()
        if not selection:
            return
        index = selection[0]
        task_id = self.tasks[index][0]
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()
        self.load_tasks()