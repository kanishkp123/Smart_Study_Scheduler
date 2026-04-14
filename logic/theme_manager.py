# logic/theme_manager.py

import tkinter as tk
from tkinter import ttk

class ThemeManager:
    def __init__(self, root):
        self.root = root
        self.theme = "light"
        self.set_theme("light")

    def toggle_theme(self):
        self.theme = "dark" if self.theme == "light" else "light"
        self.set_theme(self.theme)

    def set_theme(self, theme):
        if theme == "dark":
            style = ttk.Style()
            self.root.configure(bg="#2b2b2b")
            style.theme_use("clam")
            style.configure("TFrame", background="#2b2b2b")
            style.configure("TLabel", background="#2b2b2b", foreground="#ffffff")
            style.configure("TButton", background="#3c3f41", foreground="#ffffff")
            style.configure("Treeview", background="#3c3f41", foreground="#ffffff", fieldbackground="#3c3f41")
        else:
            style = ttk.Style()
            self.root.configure(bg="#f0f0f0")
            style.theme_use("default")
            style.configure("TFrame", background="#f0f0f0")
            style.configure("TLabel", background="#f0f0f0", foreground="#000000")
            style.configure("TButton", background="#ffffff", foreground="#000000")
            style.configure("Treeview", background="#ffffff", foreground="#000000", fieldbackground="#ffffff")