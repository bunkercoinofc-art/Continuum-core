"""Durable local task queue for resource-constrained devices."""
import sqlite3
import time
import uuid
from contextlib import closing

class Queue:
    def __init__(self, path):
        self.path = path
        with closing(self.connect()) as db:
            db.execute("""CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY, payload TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0,
                token TEXT, expires REAL)""")
            db.commit()

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    def submit(self, payload):
        key = uuid.uuid4().hex
        with closing(self.connect()) as db, db:
            db.execute("INSERT INTO tasks(id,payload) VALUES (?,?)", (key,payload))
        return key

    def claim(self, lease=60, max_attempts=3):
        if lease <= 0 or max_attempts < 1:
            raise ValueError("Invalid lease or attempt limit")
        now = time.time()
        token = uuid.uuid4().hex
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE tasks SET state='pending',token=NULL,expires=NULL WHERE state='running' AND expires<=?", (now,))
            db.execute("UPDATE tasks SET state='failed' WHERE state='pending' AND attempts>=?", (max_attempts,))
            row = db.execute("SELECT id,payload FROM tasks WHERE state='pending' ORDER BY rowid LIMIT 1").fetchone()
            if row is None:
                return None
            db.execute("UPDATE tasks SET state='running',attempts=attempts+1,token=?,expires=? WHERE id=?", (token,now+lease,row[0]))
            return (*row,token)

    def complete(self, key, token):
        with closing(self.connect()) as db, db:
            return db.execute("UPDATE tasks SET state='done',token=NULL,expires=NULL WHERE id=? AND token=? AND state='running' AND expires>?", (key,token,time.time())).rowcount == 1
