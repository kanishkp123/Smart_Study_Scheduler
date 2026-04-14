import tkinter as tk
from tkinter import simpledialog, messagebox
from db.database import get_connection

class LockScreen:
    def __init__(self, root, unlock_callback):
        self.root = root
        self.unlock_callback = unlock_callback
        self.top = tk.Toplevel(root)
        self.top.title("Unlock Smart Study Scheduler")
        self.top.geometry("300x150")
        self.top.protocol("WM_DELETE_WINDOW", self.root.quit)
        tk.Label(self.top, text="Enter PIN to unlock:").pack(pady=10)
        self.pin_entry = tk.Entry(self.top, show="*")
        self.pin_entry.pack(pady=5)
        tk.Button(self.top, text="Unlock", command=self.check_pin).pack(pady=10)
        self.pin_entry.bind("<Return>", lambda e: self.check_pin())
        self.top.grab_set()
        self.top.focus_set()
        self.pin_entry.focus_set()
        # Set default PIN if not set
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT value FROM user_settings WHERE key='pin'")
        row = c.fetchone()
        if not row:
            c.execute("INSERT INTO user_settings (key, value) VALUES ('pin', '1234')")
            conn.commit()
        conn.close()

    def check_pin(self):
        pin = self.pin_entry.get()
        conn = get_connection()
        c = conn.cursor()
        c.execute("SELECT value FROM user_settings WHERE key='pin'")
        row = c.fetchone()
        conn.close()
        if row and pin == row[0]:
            self.top.destroy()
            self.unlock_callback()
        else:
            messagebox.showerror("Error", "Incorrect PIN")
