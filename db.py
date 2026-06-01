
import sqlite3
conn = sqlite3.connect("bots.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS bots(name TEXT PRIMARY KEY, path TEXT)")
conn.commit()
