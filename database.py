import sqlite3

conn = sqlite3.connect("skillbridge.db")

conn.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fullname TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS skills(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    offered_skill TEXT NOT NULL,
    wanted_skill TEXT NOT NULL
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS requests(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender TEXT NOT NULL,
    receiver TEXT NOT NULL,
    skill TEXT NOT NULL,
    status TEXT DEFAULT 'Pending'
)
""")


conn.execute("""
CREATE TABLE IF NOT EXISTS feedback(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    partner TEXT NOT NULL,
    rating TEXT NOT NULL,
    review TEXT NOT NULL
)
""")

try:
    conn.execute("ALTER TABLE users ADD COLUMN bio TEXT")
except:
    pass
conn.commit()
conn.close()

print("Database Created Successfully")