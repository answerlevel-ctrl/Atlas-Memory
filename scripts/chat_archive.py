#!/usr/bin/env python3
"""Local-first ChatGPT export archive. Never uploads conversations to GitHub."""
import argparse, json, sqlite3, sys
from pathlib import Path
from datetime import datetime, timezone

SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS conversations (
 id TEXT PRIMARY KEY, title TEXT, create_time REAL, update_time REAL,
 source_file TEXT, raw_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS messages (
 id TEXT PRIMARY KEY, conversation_id TEXT NOT NULL, parent_id TEXT,
 author TEXT, role TEXT, created_at REAL, text TEXT NOT NULL, raw_json TEXT NOT NULL,
 FOREIGN KEY(conversation_id) REFERENCES conversations(id)
);
CREATE VIRTUAL TABLE IF NOT EXISTS message_fts USING fts5(
 message_id UNINDEXED, conversation_id UNINDEXED, title, role, text,
 tokenize='unicode61'
);
CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at);
"""

def extract_text(content):
    if not isinstance(content, dict): return ""
    parts = content.get("parts", [])
    out=[]
    for part in parts if isinstance(parts,list) else []:
        if isinstance(part,str): out.append(part)
        elif isinstance(part,dict):
            for key in ("text","transcript","caption"):
                if isinstance(part.get(key),str): out.append(part[key])
    if not out and isinstance(content.get("text"),str): out.append(content["text"])
    return "\n".join(x for x in out if x).strip()

def normalize_conversation(conv):
    cid=str(conv.get("id") or conv.get("conversation_id") or "")
    if not cid: return None
    mapping=conv.get("mapping") or {}
    rows=[]
    for node_id,node in mapping.items():
        msg=(node or {}).get("message")
        if not isinstance(msg,dict): continue
        mid=str(msg.get("id") or node_id)
        author=msg.get("author") or {}
        role=str(author.get("role") or "unknown")
        text=extract_text(msg.get("content") or {})
        if not text: continue
        rows.append({
            "id":mid,"conversation_id":cid,
            "parent_id":(node or {}).get("parent"),
            "author":str(author.get("name") or role),"role":role,
            "created_at":msg.get("create_time"),
            "text":text,"raw_json":json.dumps(msg,ensure_ascii=False)
        })
    rows.sort(key=lambda x:(x["created_at"] is None,x["created_at"] or 0,x["id"]))
    return {
        "id":cid,"title":str(conv.get("title") or "Untitled"),
        "create_time":conv.get("create_time"),"update_time":conv.get("update_time"),
        "messages":rows,"raw_json":json.dumps(conv,ensure_ascii=False)
    }

def import_export(export_path, db_path):
    data=json.loads(Path(export_path).read_text(encoding="utf-8"))
    if not isinstance(data,list): raise ValueError("Expected ChatGPT conversations.json (top-level array).")
    db=sqlite3.connect(db_path)
    db.executescript(SCHEMA)
    added=0; skipped=0
    with db:
        for raw in data:
            c=normalize_conversation(raw)
            if not c: skipped+=1; continue
            db.execute("""INSERT INTO conversations VALUES(?,?,?,?,?,?)
              ON CONFLICT(id) DO UPDATE SET title=excluded.title,
              update_time=excluded.update_time, source_file=excluded.source_file,
              raw_json=excluded.raw_json""",
              (c["id"],c["title"],c["create_time"],c["update_time"],str(export_path),c["raw_json"]))
            for m in c["messages"]:
                cur=db.execute("""INSERT OR IGNORE INTO messages
                  VALUES(?,?,?,?,?,?,?,?)""",
                  (m["id"],m["conversation_id"],m["parent_id"],m["author"],m["role"],
                   m["created_at"],m["text"],m["raw_json"]))
                if cur.rowcount:
                    db.execute("INSERT INTO message_fts VALUES(?,?,?,?,?)",
                      (m["id"],c["id"],c["title"],m["role"],m["text"]))
                    added+=1
    db.close()
    return {"conversations_seen":len(data),"messages_added":added,"invalid_conversations_skipped":skipped}

def search(db_path, query, limit=10):
    db=sqlite3.connect(db_path); db.row_factory=sqlite3.Row
    terms=[x for x in query.split() if x]
    if not terms: return []
    # FTS phrase/AND search first; quote terms to avoid FTS operators in user input.
    match=" AND ".join('"'+t.replace('"','""')+'"' for t in terms)
    try:
        rows=db.execute("""SELECT f.conversation_id,c.title,m.role,m.created_at,m.text,m.id
          FROM message_fts f JOIN messages m ON m.id=f.message_id
          JOIN conversations c ON c.id=m.conversation_id
          WHERE message_fts MATCH ? ORDER BY bm25(message_fts) LIMIT ?""",(match,limit)).fetchall()
    except sqlite3.OperationalError:
        rows=[]
    if not rows:
        like="%"+query+"%"
        rows=db.execute("""SELECT m.conversation_id,c.title,m.role,m.created_at,m.text,m.id
          FROM messages m JOIN conversations c ON c.id=m.conversation_id
          WHERE m.text LIKE ? ORDER BY m.created_at DESC LIMIT ?""",(like,limit)).fetchall()
    result=[dict(r) for r in rows]; db.close(); return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    i=sub.add_parser("import"); i.add_argument("export"); i.add_argument("--db",default=str(Path.home()/".atlas-memory"/"archive.sqlite3"))
    s=sub.add_parser("search"); s.add_argument("query"); s.add_argument("--db",default=str(Path.home()/".atlas-memory"/"archive.sqlite3")); s.add_argument("-n","--limit",type=int,default=10)
    a=p.parse_args()
    if a.command=="import":
        Path(a.db).parent.mkdir(parents=True,exist_ok=True)
        print(json.dumps(import_export(a.export,a.db),ensure_ascii=False))
    else:
        if not Path(a.db).exists(): raise SystemExit("Archive not found. Import an export first.")
        for r in search(a.db,a.query,a.limit):
            stamp=datetime.fromtimestamp(r["created_at"],timezone.utc).isoformat() if r["created_at"] else "unknown time"
            print(f'\n[{stamp}] {r["title"]} / {r["role"]} / {r["id"]}\n{r["text"][:1800]}')
if __name__=="__main__": main()
