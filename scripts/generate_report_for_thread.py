import sys, sqlite3, os
sys.path.insert(0, os.path.abspath('.'))
from backend.app.nodes import diagnostic_agent
from backend.app.nodes import report_agent
from backend.app import database

if len(sys.argv) < 2:
    print('Usage: python generate_report_for_thread.py <thread_id> [physician_treatment]')
    raise SystemExit(1)

thread_id = sys.argv[1]
physician_treatment = sys.argv[2] if len(sys.argv) > 2 else 'Traitement non fourni par le médecin.'

# Find session id by thread_id
conn = sqlite3.connect(os.path.join('backend','medassist.db'))
conn.row_factory = sqlite3.Row
cur = conn.cursor()
row = cur.execute('SELECT id FROM chat_sessions WHERE thread_id = ?', (thread_id,)).fetchone()
if not row:
    print('Session not found for thread_id', thread_id)
    raise SystemExit(1)
session_id = row['id']

# Fetch messages
rows = cur.execute('SELECT role, content FROM chat_messages WHERE session_id = ? ORDER BY timestamp ASC', (session_id,)).fetchall()
messages = []
for r in rows:
    # Convert DB messages to dicts expected by analyze_complete_case
    messages.append({'role': r['role'], 'content': r['content']})

# Analyze case
analysis = diagnostic_agent.analyze_complete_case(messages)
interim = diagnostic_agent.generate_personalized_recommendations(messages)

report = diagnostic_agent.generate_professional_report(analysis['symptoms'], analysis['risks'], interim, physician_treatment, messages)

# Save report as a message
database.add_message(session_id, 'report', report)

print('Report generated and saved to DB as message role=report')
print('---REPORT START---')
print(report)
print('---REPORT END---')
