import tkinter as tk
from tkinter import ttk
import json
import os

class ThemeSwitcher:
    def __init__(self, root):
        self.root = root
        self.current_theme = "light"
        self.colors = self.load_colors()
        self.apply_theme()

    def load_colors(self):
        colors_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'styles', 'colors.json')
        try:
            with open(colors_path, 'r') as f:
                return json.load(f)
        except Exception:
            # fallback colors
            return {
                "light": {"background": "#ffffff", "foreground": "#000000", "primary": "#2196F3"},
                "dark": {"background": "#222222", "foreground": "#eeeeee", "primary": "#90CAF9"}
            }

    def toggle_theme(self):
        self.current_theme = "dark" if self.current_theme == "light" else "light"
        self.apply_theme()

    def apply_theme(self):
        style = ttk.Style(self.root)
        theme = self.colors.get(self.current_theme, self.colors["light"])
        bg = theme["background"]
        fg = theme["foreground"]
        style.theme_use("clam" if self.current_theme == "dark" else "default")
        style.configure(".", background=bg, foreground=fg, fieldbackground=bg)
        style.configure("Treeview", background=bg, foreground=fg, fieldbackground=bg)
        style.configure("TButton", background=theme["primary"], foreground=fg)
        self.root.configure(bg=bg)
