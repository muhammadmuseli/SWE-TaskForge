import sqlite3
from contextlib import closing
import json
from pathlib import Path

def save(kind, payload, path=None):
    path = path or Path(__file__).parent / 'data' / 'history.sqlite3'
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.execute('CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, kind TEXT, payload TEXT)')
        db.execute('INSERT INTO events(kind,payload) VALUES (?,?)', (kind,json.dumps(payload)))
        db.commit()

def load(path=None):
    path = path or Path(__file__).parent / 'data' / 'history.sqlite3'
    if not Path(path).exists(): return []
    with closing(sqlite3.connect(path)) as db:
        return [{'id':i,'created':c,'kind':k,'payload':json.loads(p)} for i,c,k,p in db.execute('SELECT id,created,kind,payload FROM events ORDER BY id DESC')]
