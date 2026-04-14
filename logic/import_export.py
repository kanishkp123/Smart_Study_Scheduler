import csv
from tkinter import filedialog, messagebox
from db.database import get_connection

def import_flashcards_csv():
    path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
    if not path:
        return
    conn = get_connection()
    c = conn.cursor()
    with open(path, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if len(row) >= 2:
                c.execute("INSERT INTO flashcards (question, answer) VALUES (?, ?)", (row[0], row[1]))
    conn.commit()
    conn.close()
    messagebox.showinfo("Import", "Flashcards imported.")

def export_flashcards_csv():
    path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
    if not path:
        return
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT question, answer FROM flashcards")
    with open(path, "w", newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        for row in c.fetchall():
            writer.writerow(row)
    conn.close()
    messagebox.showinfo("Export", "Flashcards exported.")