from db.database import get_connection

def search_all(query):
    conn = get_connection()
    c = conn.cursor()
    results = {"tasks": [], "flashcards": [], "subjects": []}
    c.execute("SELECT id, title FROM tasks WHERE title LIKE ?", ('%' + query + '%',))
    results["tasks"] = c.fetchall()
    c.execute("SELECT id, question FROM flashcards WHERE question LIKE ?", ('%' + query + '%',))
    results["flashcards"] = c.fetchall()
    c.execute("SELECT id, name FROM subjects WHERE name LIKE ?", ('%' + query + '%',))
    results["subjects"] = c.fetchall()
    conn.close()
    return results