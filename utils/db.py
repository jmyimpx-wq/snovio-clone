import sqlite3
from typing import Iterable, List, Dict, Any, Optional
import pandas as pd
from pathlib import Path

DB_PATH = Path("db.sqlite3")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS leads(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            first_name TEXT,
            last_name TEXT,
            company TEXT,
            domain TEXT,
            tags TEXT,
            regex_ok INTEGER DEFAULT 0,
            domain_ok INTEGER DEFAULT 0,
            mx_ok INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Unknown'
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS campaigns(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            created_at TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS campaign_steps(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER,
            step_order INTEGER,
            subject TEXT,
            body TEXT,
            delay_days INTEGER DEFAULT 0,
            FOREIGN KEY(campaign_id) REFERENCES campaigns(id)
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS messages(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            campaign_id INTEGER,
            lead_email TEXT,
            subject TEXT,
            body TEXT,
            status TEXT DEFAULT 'Scheduled',
            sent_at TEXT,
            FOREIGN KEY(campaign_id) REFERENCES campaigns(id)
        )""")
        conn.commit()

def upsert_leads(df: pd.DataFrame):
    if "email" not in df.columns:
        raise ValueError("DataFrame must contain an 'email' column.")
    cols = ["email","first_name","last_name","company","domain","tags"]
    for col in cols:
        if col not in df.columns:
            df[col] = None
    with get_conn() as conn:
        for _, row in df.iterrows():
            conn.execute("""INSERT INTO leads(email, first_name, last_name, company, domain, tags)
                            VALUES(?,?,?,?,?,?)
                            ON CONFLICT(email) DO UPDATE SET
                                first_name=excluded.first_name,
                                last_name=excluded.last_name,
                                company=excluded.company,
                                domain=excluded.domain,
                                tags=excluded.tags
                        """,
                        (str(row["email"]).strip(),
                         row.get("first_name"),
                         row.get("last_name"),
                         row.get("company"),
                         row.get("domain"),
                         row.get("tags")))
        conn.commit()

def get_leads(limit: Optional[int]=None) -> pd.DataFrame:
    q = "SELECT * FROM leads ORDER BY id DESC"
    if limit:
        q += f" LIMIT {int(limit)}"
    with get_conn() as conn:
        df = pd.read_sql_query(q, conn)
    return df

def update_validation(email: str, regex_ok: bool, domain_ok: bool, mx_ok: bool, status: str):
    with get_conn() as conn:
        conn.execute("""UPDATE leads SET regex_ok=?, domain_ok=?, mx_ok=?, status=? WHERE email=?""",
                     (int(regex_ok), int(domain_ok), int(mx_ok), status, email))
        conn.commit()

def create_campaign(name: str, created_at: str) -> int:
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO campaigns(name, created_at) VALUES(?,?)", (name, created_at))
        conn.commit()
        return cur.lastrowid

def add_campaign_step(campaign_id: int, step_order: int, subject: str, body: str, delay_days: int=0):
    with get_conn() as conn:
        conn.execute("""INSERT INTO campaign_steps(campaign_id, step_order, subject, body, delay_days)
                        VALUES(?,?,?,?,?)""", (campaign_id, step_order, subject, body, delay_days))
        conn.commit()

def get_campaigns() -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM campaigns ORDER BY id DESC", conn)

def get_campaign_steps(campaign_id: int) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM campaign_steps WHERE campaign_id=? ORDER BY step_order ASC",
                                 conn, params=(campaign_id,))

def schedule_messages(campaign_id: int, emails: list, subject: str, body: str):
    with get_conn() as conn:
        for e in emails:
            conn.execute("""INSERT INTO messages(campaign_id, lead_email, subject, body, status)
                            VALUES(?,?,?,?, 'Scheduled')""", (campaign_id, e, subject, body))
        conn.commit()

def get_messages(campaign_id: int) -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM messages WHERE campaign_id=? ORDER BY id DESC",
                                 conn, params=(campaign_id,))

def update_message_status(msg_id: int, status: str, sent_at: str=None):
    with get_conn() as conn:
        conn.execute("UPDATE messages SET status=?, sent_at=? WHERE id=?", (status, sent_at, msg_id))
        conn.commit()
