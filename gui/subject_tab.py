import tkinter as tk
from tkinter import ttk, simpledialog, colorchooser, messagebox
from db.database import get_connection

class SubjectTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.tree = ttk.Treeview(self, columns=("Color",), show="headings")
        self.tree.heading("Color", text="Color")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.add_button = ttk.Button(self, text="Add Subject", command=self.add_subject)
        self.add_button.pack(side="left", padx=5)
        self.edit_button = ttk.Button(self, text="Edit Subject", command=self.edit_subject)
        self.edit_button.pack(side="left", padx=5)
        self.color_button = ttk.Button(self, text="Change Color", command=self.change_color)
        self.color_button.pack(side="left", padx=5)
        self.delete_button = ttk.Button(self, text="Delete Subject", command=self.delete_subject)
        self.delete_button.pack(side="left", padx=5)
        self.load_subjects()

    def load_subjects(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT id, name, color FROM subjects")
        for sid, name, color in c.fetchall():
            self.tree.insert("", "end", iid=sid, values=(f"{name} ({color})",))
        conn.close()

    def add_subject(self):
        name = simpledialog.askstring("Subject Name", "Enter subject name:")
        if not name:
            return
        conn = get_connection()
        c = conn.cursor()
        c.execute("INSERT INTO subjects (name) VALUES (?)", (name,))
        conn.commit()
        conn.close()
        self.load_subjects()

    def edit_subject(self):
        selected = self.tree.selection()
        if not selected:
            return
        sid = selected[0]
        new_name = simpledialog.askstring("Edit Subject", "New name:")
        if new_name:
            conn = get_connection()
            c = conn.cursor()
            c.execute("UPDATE subjects SET name=? WHERE id=?", (new_name, sid))
            conn.commit()
            conn.close()
            self.load_subjects()

    def change_color(self):
        selected = self.tree.selection()
        if not selected:
            return
        sid = selected[0]
        color = colorchooser.askcolor()[1]
        if color:
            conn = get_connection()
            c = conn.cursor()
            c.execute("UPDATE subjects SET color=? WHERE id=?", (color, sid))
            conn.commit()
            conn.close()
            self.load_subjects()

    def delete_subject(self):
        selected = self.tree.selection()
        if not selected:
            return
        sid = selected[0]
        if messagebox.askyesno("Delete", "Delete this subject? This will not delete related tasks/flashcards."):
            conn = get_connection()
            c = conn.cursor()
            c.execute("DELETE FROM subjects WHERE id=?", (sid,))
            conn.commit()
            conn.close()
            self.load_subjects()
