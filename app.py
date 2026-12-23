"""KapSync - local, single-user classroom demo."""
import uuid, datetime, os, sys, sqlite3, json, webbrowser, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parent
MYSQL = '--mysql' in sys.argv
from urllib.parse import urlsplit, parse_qs

def connect():
    if MYSQL:
        import mysql.connector
        return mysql.connector.connect(**config)
    db = sqlite3.connect(ROOT / 'demo.sqlite')
    db.execute('PRAGMA foreign_keys=ON')
    if not db.execute("SELECT name FROM sqlite_master WHERE name='cadet'").fetchone():
        schema = (ROOT/'setup.sql').read_text().split('USE cadetday_xii;')[1]
        db.executescript('BEGIN;'+schema+'COMMIT;')
    return db

def run(db,sql,args=()):
    cur = db.cursor()
    cur.execute(sql.replace('?', '%s') if MYSQL else sql,args)
    if cur.description:
        keys = [col[0] for col in cur.description]
        result = [dict(zip(keys,row)) for row in cur.fetchall()]
    else:
        result = []
    cur.close()
    return result

def snapshot(db, date):
    people = run(db,'''SELECT c.cid,first_name,grade,title,COALESCE(m.status,'Unmarked') AS status,
        (SELECT COUNT(*) FROM duty d WHERE d.cid=c.cid AND d.duty_day<?) AS turns
        FROM cadet c JOIN house USING(hid) LEFT JOIN muster m ON c.cid=m.cid
        AND m.duty_day=? ORDER BY c.cid''',(date,date))
    jobs = run(db,'SELECT task,cid FROM duty WHERE duty_day=? ORDER BY task',(date,))
    awards = run(db,'''SELECT title,award,honour.division,report_id FROM honour
        JOIN house USING(hid) ORDER BY report_id,award,honour.division''')
    entries = run(db,'SELECT * FROM planner ORDER BY due_day,details,entry_id')
    for row in entries:
        row['due_day'] = str(row['due_day'])
    return dict(date=date,entries=entries,people=people,jobs=jobs,awards=awards,engine='MySQL' if MYSQL else 'SQLite')

def change(db,data,date):
    cid = int(data['cid'])
    if data['action']=='add':
        category = data['category']
        day = datetime.date.fromisoformat(data['day']).isoformat()
        title = str(data['value']).strip()
        minutes = 0 if category=='Kit' else int(data['minutes'])
        if category not in ('Prep','Training','Kit') or not 1<=len(title)<=80:
            raise ValueError()
        if category!='Kit' and not 1<=minutes<=600:
            raise ValueError()
        if not run(db,'SELECT cid FROM cadet WHERE cid=?',(cid,)):
            raise ValueError()
        run(db,'INSERT INTO planner VALUES (?,?,?,?,?,?,0)',
            (uuid.uuid4().hex,cid,day,category,title,minutes))
    elif data['action'] in ('finish','reopen','remove'):
        args=(cid,data['value'])
        if not run(db,'SELECT cid FROM planner WHERE cid=? AND entry_id=?',args):
            raise ValueError()
        if data['action']=='remove':
            run(db,'DELETE FROM planner WHERE cid=? AND entry_id=?',args)
        else:
            run(db,'UPDATE planner SET done=? WHERE cid=? AND entry_id=?',
                (int(data['action']=='finish'),)+args)
    elif data['action']=='status' and data['value'] in ('Present','Away','Event','Unmarked'):
        if not run(db,'SELECT cid FROM cadet WHERE cid=?',(cid,)):
            raise ValueError()
        if run(db,'SELECT cid FROM muster WHERE duty_day=? AND cid=?',(date,cid)):
            if data['value']=='Unmarked':
                if run(db,'SELECT cid FROM duty WHERE duty_day=? AND cid=?',(date,cid)):
                    raise ValueError()
                run(db,'DELETE FROM muster WHERE duty_day=? AND cid=?',(date,cid))
            else:
                run(db,'UPDATE muster SET status=? WHERE duty_day=? AND cid=?',(data['value'],date,cid))
        elif data['value']!='Unmarked':
            run(db,'INSERT INTO muster VALUES (?,?,?)',(date,cid,data['value']))
    elif data['action']=='release':
        run(db,'DELETE FROM duty WHERE duty_day=? AND task=? AND cid=?',(date,data['value'],cid))
    elif data['action'] in ('assign','create'):
        eligible = run(db,"""SELECT cid FROM muster WHERE duty_day=? AND status='Present'
            AND cid=? AND cid NOT IN (SELECT cid FROM duty WHERE duty_day=?)""",(date,cid,date))
        task=data['value'].strip()
        existing=run(db,'SELECT cid FROM duty WHERE duty_day=? AND LOWER(task)=LOWER(?)',(date,task))
        if not eligible or not 1<=len(task)<=35:
            raise ValueError()
        if data['action']=='create' and not existing:
            run(db,'INSERT INTO duty VALUES (?,?,?)',(date,task,cid))
        elif data['action']=='assign' and existing:
            run(db,'UPDATE duty SET cid=? WHERE duty_day=? AND task=?',(cid,date,task))
        else:
            raise ValueError()
    else:
        raise ValueError()

class Handler(BaseHTTPRequestHandler):
    timeout=10

    def parse_request(self):
        if not super().parse_request():
            return False
        if self.headers.get("Host") != "127.0.0.1:"+str(self.server.server_port):
            self.send_error(403)
            return False
        return True

    def reply(self,body,mime='application/json',code=200):
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':
            return self.reply((ROOT/'index.html').read_bytes(),'text/html')
        if urlsplit(self.path).path!='/api':
            return self.send_error(404)
        self.api(None)

    def do_POST(self):
        if urlsplit(self.path).path!='/api' or self.headers.get('Origin')!=url or self.headers.get('Content-Type')!='application/json':
            return self.send_error(403)
        try:
            length=int(self.headers['Content-Length'])
            if not 0 < length <= 2048 or self.headers.get('Transfer-Encoding'):
                return self.send_error(413)
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict): raise ValueError()
        except (ValueError,TypeError):
            return self.send_error(400)
        self.api(data)

    def api(self,data):
        db=connect()
        try:
            raw=parse_qs(urlsplit(self.path).query)['date'][0]
            date=datetime.date.fromisoformat(raw).isoformat()
            if date!=raw or date<'1000-01-01':
                raise ValueError()
            if data is not None:
                change(db,data,date)
            body=json.dumps(snapshot(db,date)).encode()
            db.commit()
            self.reply(body)
        except (ValueError,KeyError,TypeError,OverflowError):
            db.rollback()
            self.reply(b'{"error":"Check the date, task name and availability. Release an assigned duty before clearing attendance."}',code=409)
        finally:
            db.close()

if __name__=='__main__':
    if MYSQL:
        from getpass import getpass
        config=dict(user=input('MySQL username: '),password=getpass('Password: '),
                    database='cadetday_xii',host='localhost')
        if os.getenv('MYSQL_UNIX_PORT'):
            config['unix_socket']=os.environ['MYSQL_UNIX_PORT']
    db=connect()
    snapshot(db,datetime.date.today().isoformat())
    db.close()
    server=HTTPServer(('127.0.0.1',0),Handler)
    url='http://127.0.0.1:'+str(server.server_port)
    print('KapSync',url,' | Ctrl+C to stop',flush=True)
    if '--no-browser' not in sys.argv:
        threading.Timer(.4,webbrowser.open,args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
