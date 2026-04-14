import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
from db.database import get_connection

class GoalTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, columns=("Type", "Target", "Progress", "Due"), show="headings")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Target", text="Target")
        self.tree.heading("Progress", text="Progress")
        self.tree.heading("Due", text="Due Date")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.add_button = ttk.Button(self, text="Add Goal", command=self.add_goal)
        self.add_button.pack(side="left", padx=5)
        self.load_goals()

    def load_goals(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id, target_type, target_value, progress, due_date FROM goals")
        for gid, typ, target, prog, due in c.fetchall():
            self.tree.insert("", "end", iid=gid, values=(typ, target, prog, due or ""))
        conn.close()

    def add_goal(self):
        desc = simpledialog.askstring("Goal", "Goal description:")
        typ = simpledialog.askstring("Type", "Type (task/time):")
        target = simpledialog.askinteger("Target", "Target value:")
        due = simpledialog.askstring("Due Date", "Due date (YYYY-MM-DD):")
        if not desc or not typ or not target:
            return
        conn = get_connection()
        c = conn.cursor()
        c.execute("INSERT INTO goals (description, target_type, target_value, due_date) VALUES (?, ?, ?, ?)",
                  (desc, typ, target, due))
        conn.commit()
        conn.close()
        self.load_goals()
