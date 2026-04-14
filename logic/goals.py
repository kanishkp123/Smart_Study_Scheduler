from db.database import get_connection

def update_goal_progress(goal_id, progress):
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE goals SET progress=? WHERE id=?", (progress, goal_id))
    conn.commit()
    conn.close()

# Optionally, you can add more goal-related logic here, such as checking goal completion, listing goals, etc.