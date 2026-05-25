import sqlite3, os

db = os.path.join('backend', 'medassist.db')
if not os.path.exists(db):
    print('DB not found:', db)
    raise SystemExit(1)
conn = sqlite3.connect(db)
cur = conn.cursor()
cur.execute('SELECT id, user_id, thread_id, created_at, updated_at FROM chat_sessions ORDER BY id DESC')
rows = cur.fetchall()
for r in rows[:10]:
    print(r)
conn.close()
