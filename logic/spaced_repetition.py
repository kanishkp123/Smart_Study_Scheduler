# logic/spaced_repetition.py

import datetime
from db.database import get_connection

def update_flashcard_review(card_id, quality):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT interval, repetitions, ease_factor FROM flashcards WHERE id = ?", (card_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return

    interval, repetitions, ef = row

    if quality < 3:
        repetitions = 0
        interval = 1
    else:
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = round(interval * ef)
        repetitions += 1
        ef += (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        if ef < 1.3:
            ef = 1.3

    next_review = (datetime.date.today() + datetime.timedelta(days=interval)).isoformat()

    cursor.execute("""
        UPDATE flashcards SET interval = ?, repetitions = ?, ease_factor = ?, next_review = ?
        WHERE id = ?
    """, (interval, repetitions, ef, next_review, card_id))

    conn.commit()
    conn.close()