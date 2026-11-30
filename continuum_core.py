"""Small persistent task queue for resource-constrained devices."""
import sqlite3
import time
import uuid

class Queue:
    def __init__(self, path):
        self.db = sqlite3.connect(path, timeout=10)
        self.db.execute("CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, payload TEXT NOT NULL, state TEXT NOT NULL, token TEXT, deadline REAL)")
    def enqueue(self, payload):
        ident = uuid.uuid4().hex
        with self.db:
            self.db.execute("INSERT INTO tasks VALUES (?, ?, 'pending', NULL, NULL)", (ident, payload))
        return ident
    def claim(self, seconds=60):
        if not 0 < seconds <= 3600:
            raise ValueError("invalid lease")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            now = time.time()
            row = self.db.execute("SELECT id,payload FROM tasks WHERE state='pending' OR (state='running' AND deadline<=?) ORDER BY rowid LIMIT 1", (now,)).fetchone()
            if row is None:
                return None
            token = uuid.uuid4().hex
            self.db.execute("UPDATE tasks SET state='running',token=?,deadline=? WHERE id=?", (token,now+seconds,row[0]))
            return (*row,token)
    def complete(self, ident, token):
        with self.db:
            return self.db.execute("UPDATE tasks SET state='done',token=NULL,deadline=NULL WHERE id=? AND token=? AND state='running' AND deadline>?", (ident,token,time.time())).rowcount == 1
    def close(self):
        self.db.close()
