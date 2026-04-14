from db.database import get_connection
from datetime import datetime

def reschedule_missed_tasks():
    conn = get_connection()
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("UPDATE tasks SET due_date=? WHERE completed=0 AND due_date<?", (today, today))
    conn.commit()
    conn.close()