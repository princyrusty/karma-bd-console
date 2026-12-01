"""Small SQLite store for the pipeline and for the clients used by the Connect tab."""
import json
import os
import sqlite3
from datetime import date
from typing import List, Optional

STAGES = ["New", "Contacted", "Replied", "Meeting", "Proposal", "Won", "Lost"]


class Store:
    def __init__(self, path: Optional[str] = None):
        path = path or os.environ.get("KARMA_DB", "data/karma.db")
        if path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS pipeline(id INTEGER PRIMARY KEY, name TEXT, field TEXT, phone TEXT, email TEXT,
            website TEXT, stage TEXT DEFAULT 'New', notes TEXT DEFAULT '', next_action TEXT DEFAULT '',
            next_date TEXT DEFAULT '', service TEXT DEFAULT '', added TEXT, data TEXT);
        CREATE UNIQUE INDEX IF NOT EXISTS pipe_u ON pipeline(name, phone);
        CREATE TABLE IF NOT EXISTS usage(key TEXT, month TEXT, n INTEGER DEFAULT 0, PRIMARY KEY(key, month));
        CREATE TABLE IF NOT EXISTS clients(id INTEGER PRIMARY KEY, name TEXT UNIQUE, category TEXT, city TEXT,
            offers TEXT, needs TEXT, contact TEXT);
        """)

    def add_prospects(self, prospects) -> int:
        n = 0
        for p in prospects:
            cur = self.db.execute(
                "INSERT OR IGNORE INTO pipeline(name,field,phone,email,website,service,added,data) VALUES(?,?,?,?,?,?,?,?)",
                (p.name, p.field_label, p.phone, p.email, p.website, p.service, date.today().isoformat(),
                 json.dumps(p.__dict__, default=str)))
            n += cur.rowcount
        self.db.commit()
        return n

    def pipeline(self, stage: Optional[str] = None) -> List[dict]:
        q, a = "SELECT * FROM pipeline", ()
        if stage:
            q, a = q + " WHERE stage=?", (stage,)
        return [dict(r) for r in self.db.execute(q + " ORDER BY id DESC", a)]

    def update(self, pid: int, **kw):
        allowed = {"stage", "notes", "next_action", "next_date"}
        kw = {k: v for k, v in kw.items() if k in allowed}
        if kw:
            self.db.execute(f"UPDATE pipeline SET {', '.join(k + '=?' for k in kw)} WHERE id=?", (*kw.values(), pid))
            self.db.commit()

    def due(self, today: Optional[date] = None) -> List[dict]:
        t = (today or date.today()).isoformat()
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM pipeline WHERE next_date!='' AND next_date<=? AND stage NOT IN ('Won','Lost') ORDER BY next_date", (t,))]

    def counts(self) -> dict:
        c = {s: 0 for s in STAGES}
        for r in self.db.execute("SELECT stage, COUNT(*) n FROM pipeline GROUP BY stage"):
            c[r["stage"]] = r["n"]
        return c

    def delete(self, pid: int):
        self.db.execute("DELETE FROM pipeline WHERE id=?", (pid,))
        self.db.commit()

    def usage(self, key: str, today: Optional[date] = None) -> int:
        m = (today or date.today()).strftime("%Y-%m")
        r = self.db.execute("SELECT n FROM usage WHERE key=? AND month=?", (key, m)).fetchone()
        return r["n"] if r else 0

    def bump(self, key: str, cap: int, today: Optional[date] = None) -> int:
        """Count one billable request. Raises ValueError (and does not count) once the cap is reached."""
        m = (today or date.today()).strftime("%Y-%m")
        n = self.usage(key, today)
        if n >= cap:
            raise ValueError(f"{key}: monthly safety cap of {cap} requests reached")
        self.db.execute("INSERT INTO usage(key,month,n) VALUES(?,?,1) ON CONFLICT(key,month) DO UPDATE SET n=n+1", (key, m))
        self.db.commit()
        return n + 1

    def add_client(self, **c):
        self.db.execute("INSERT OR REPLACE INTO clients(name,category,city,offers,needs,contact) VALUES(?,?,?,?,?,?)",
                        tuple(c.get(k, "") for k in ("name", "category", "city", "offers", "needs", "contact")))
        self.db.commit()

    def clients(self) -> List[dict]:
        return [dict(r) for r in self.db.execute("SELECT * FROM clients ORDER BY name")]

    def delete_client(self, name: str):
        self.db.execute("DELETE FROM clients WHERE name=?", (name,))
        self.db.commit()

    def export_json(self) -> str:
        return json.dumps({"pipeline": self.pipeline(), "clients": self.clients()}, indent=1)

    def import_json(self, text: str):
        d = json.loads(text)
        for r in d.get("pipeline", []):
            self.db.execute("INSERT OR IGNORE INTO pipeline(name,field,phone,email,website,stage,notes,next_action,next_date,service,added,data) "
                            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", tuple(r.get(k, "") for k in
                            ("name", "field", "phone", "email", "website", "stage", "notes", "next_action", "next_date", "service", "added", "data")))
        for c in d.get("clients", []):
            self.add_client(**c)
        self.db.commit()
