# gui/flashcard_tab.py

import tkinter as tk
from tkinter import ttk, messagebox
from db.database import get_connection
from logic.spaced_repetition import update_flashcard_review
import datetime

class FlashcardTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.create_widgets()
        self.load_flashcards()

    def create_widgets(self):
        self.question_label = tk.Label(self, text="Question:", font=("Arial", 14))
        self.question_label.pack(pady=10)

        self.question_text = tk.Text(self, height=4, width=60)
        self.question_text.pack()

        self.answer_btn = tk.Button(self, text="Show Answer", command=self.show_answer)
        self.answer_btn.pack(pady=10)

        self.answer_text = tk.Text(self, height=4, width=60, state=tk.DISABLED)
        self.answer_text.pack()

        self.rating_frame = tk.Frame(self)
        self.rating_frame.pack(pady=10)
        for label, score in zip(["Hard", "Medium", "Easy"], [0, 3, 5]):
            tk.Button(self.rating_frame, text=label, command=lambda s=score: self.rate_recall(s)).pack(side=tk.LEFT, padx=10)

    def load_flashcards(self):
        today = datetime.date.today().isoformat()
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, question, answer FROM flashcards
            WHERE next_review IS NULL OR next_review <= ?
            ORDER BY next_review ASC LIMIT 1
        """, (today,))
        self.current_card = cursor.fetchone()
        conn.close()

        if self.current_card:
            self.question_text.delete("1.0", tk.END)
            self.answer_text.configure(state=tk.NORMAL)
            self.answer_text.delete("1.0", tk.END)
            self.answer_text.configure(state=tk.DISABLED)
            self.question_text.insert(tk.END, self.current_card[1])
        else:
            self.question_text.delete("1.0", tk.END)
            self.answer_text.configure(state=tk.NORMAL)
            self.answer_text.delete("1.0", tk.END)
            self.answer_text.insert(tk.END, "No flashcards to review today.")
            self.answer_text.configure(state=tk.DISABLED)
            self.answer_btn.configure(state=tk.DISABLED)

    def show_answer(self):
        if self.current_card:
            self.answer_text.configure(state=tk.NORMAL)
            self.answer_text.delete("1.0", tk.END)
            self.answer_text.insert(tk.END, self.current_card[2])
            self.answer_text.configure(state=tk.DISABLED)

    def rate_recall(self, quality):
        if not self.current_card:
            return
        update_flashcard_review(self.current_card[0], quality)
        messagebox.showinfo("Saved", "Review recorded. Loading next card.")
        self.load_flashcards()