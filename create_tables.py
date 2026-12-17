from db import get_connection

with open("schema.sql", encoding="utf-8") as f:
    sql = f.read()

conn = get_connection()
cur = conn.cursor()
cur.execute(sql)
conn.commit()

cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name;")
for row in cur.fetchall():
    print(row[0])

cur.close()
conn.close()
