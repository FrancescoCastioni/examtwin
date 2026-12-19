"""examtwin local server: serves the app and writes its files (attempts, error reports, reviewed ticks, settings, prompts).

Run in a terminal in this folder:  python serve.py   (leave it running; Ctrl+C to stop)
Then open the address it prints (http://127.0.0.1:8770 by default) in any browser. Only this computer can reach it.
Another port:  python serve.py 8771    ·    --open also opens the page in the browser (the start-examtwin files use it)
"""
import functools, json, os, re, shutil, subprocess, sys, webbrowser
from datetime import datetime
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUBJECTS = HERE / 'subjects'
PORT = 8770
CODE_OK = re.compile(r'^[A-Z0-9]{2,8}$')                        # subject code, e.g. PHY, CY, DEMO
NAME_OK = re.compile(r'^[\w.-]+\.(txt|md)$')                    # attempt / error file names
KEY_OK = re.compile(r'^[A-Z0-9]{2,8}-[A-Z0-9]{5}\|[\w.-]+$')    # one reviewed answer: <examID>|<question id>
# files the Settings tab may write: the prompts, a subject's settings and its teacher-style note
WRITE_UP_LIST = re.compile(r'^/subjects/[A-Z0-9]{2,8}/write_up/(grades|written|closed|reviewed)\.json$')
FILE_OK = re.compile(r'^(prompts/[a-z0-9-]+\.md|subjects/[A-Z0-9]{2,8}/(subject\.json|SUBJECT\.md))$')


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):  # always serve the latest files
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def _reply(self, code, body, ctype='text/plain; charset=utf-8'):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.end_headers()
        self.wfile.write(data)

    def _json(self, obj):
        self._reply(200, json.dumps(obj), 'application/json; charset=utf-8')

    def do_GET(self):
        if self.path == '/api/subjects':
            out = []
            for f in sorted(SUBJECTS.glob('*/subject.json')):
                try:
                    d = json.loads(f.read_text(encoding='utf-8'))
                    out.append({'code': f.parent.name, 'name': d.get('name', f.parent.name)})
                except Exception as e:
                    out.append({'code': f.parent.name, 'name': f'{f.parent.name} (subject.json error: {e})', 'broken': True})
            return self._json(out)
        if self.path == '/api/prompts':
            return self._json(sorted(p.stem for p in (HERE / 'prompts').glob('*.md')))
        m = WRITE_UP_LIST.match(self.path.split('?')[0])
        if m and not (HERE / m.group(0).lstrip('/')).exists():  # not written yet = empty list, not a 404
            return self._json([])
        return super().do_GET()

    def do_POST(self):
        try:
            d = json.loads(self.rfile.read(int(self.headers['Content-Length'])).decode('utf-8'))
            route = {'/api/save': self._save, '/api/reviewed': self._reviewed, '/api/unreviewed': self._unreviewed,
                     '/api/file': self._file, '/api/remove-demo': self._remove_demo,
                     '/api/new-subject': self._new_subject, '/api/open-folder': self._open_folder}.get(self.path)
            if not route:
                return self._reply(404, 'not found')
            route(d)
        except Exception as e:
            self._reply(500, str(e))

    def _subject(self, d):
        code = d.get('subject', '')
        if not CODE_OK.match(code) or not (SUBJECTS / code / 'subject.json').exists():
            raise ValueError(f'unknown subject {code!r}')
        return SUBJECTS / code

    def _save(self, d):  # attempt write-up or error report
        sub, name = d['sub'], d['name']
        if sub not in ('errors', 'attempts') or not NAME_OK.match(name):
            return self._reply(400, 'bad file name')
        out = self._subject(d) / 'write_up' / sub / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(d['text'], encoding='utf-8')
        print('saved', out.relative_to(HERE), flush=True)
        self._reply(200, 'saved')

    def _unreviewed(self, d):  # Undo in the Reviewed tab: the answer goes back to its list
        key = d['key']
        if not KEY_OK.match(key):
            return self._reply(400, 'bad key')
        f = self._subject(d) / 'write_up' / 'reviewed.json'
        done = json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
        f.write_text(json.dumps([x for x in done if x['key'] != key], indent=1), encoding='utf-8')
        print('unreviewed', key, flush=True)
        self._reply(200, 'unreviewed')

    def _reviewed(self, d):
        key = d['key']
        if not KEY_OK.match(key):
            return self._reply(400, 'bad key')
        f = self._subject(d) / 'write_up' / 'reviewed.json'
        done = json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
        if not any(x['key'] == key for x in done):
            done.append({'key': key, 'at': datetime.now().isoformat(timespec='seconds')})
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(json.dumps(done, indent=1), encoding='utf-8')
        print('reviewed', key, flush=True)
        self._reply(200, 'reviewed')

    def _file(self, d):  # Settings tab: prompts, subject.json, SUBJECT.md
        path, text = d['path'], d['text']
        if not FILE_OK.match(path):
            return self._reply(400, 'this file cannot be edited from the page')
        if path.endswith('.json'):
            json.loads(text)  # refuse broken JSON
        out = HERE / path
        if not out.parent.exists():
            return self._reply(400, 'folder does not exist')
        out.write_text(text, encoding='utf-8')
        print('wrote', path, flush=True)
        self._reply(200, 'saved')

    def _remove_demo(self, d):
        demo = SUBJECTS / 'DEMO'
        if demo.exists():
            shutil.rmtree(demo)
            print('removed subjects/DEMO', flush=True)
        self._reply(200, 'removed')

    def _new_subject(self, d):  # onboarding wizard: create the subject's folders, subject.json and onboarding.json
        subj, code = d['subject'], d['subject'].get('code', '')
        if not CODE_OK.match(code):
            return self._reply(400, 'the code must be 2-8 capital letters or digits')
        root = SUBJECTS / code
        if root.exists():
            return self._reply(400, f'subject {code} already exists')
        if not subj.get('name') or not subj.get('exam', {}).get('sections') or not subj['exam'].get('scale'):
            return self._reply(400, 'subject is missing name, sections or scale')
        for sub in ('material/originals/course', 'material/originals/past-exams', 'material/md', 'concepts',
                    'question-bank', 'write_up/attempts', 'write_up/errors', 'write_up/reviews'):
            (root / sub).mkdir(parents=True, exist_ok=True)
        (root / 'subject.json').write_text(json.dumps(subj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        (root / 'onboarding.json').write_text(json.dumps(d['answers'], indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print('created', root.relative_to(HERE), flush=True)
        self._reply(200, 'created')

    def _open_folder(self, d):  # opens material/originals/ in the computer's file manager
        f = self._subject(d) / 'material' / 'originals'
        f.mkdir(parents=True, exist_ok=True)
        if sys.platform == 'win32':
            os.startfile(f)
        else:
            subprocess.Popen(['open' if sys.platform == 'darwin' else 'xdg-open', str(f)])
        self._reply(200, 'opened')

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    assert KEY_OK.match('PHY-7K2QX|U3-MC-04') and not KEY_OK.match('x|../a')
    assert FILE_OK.match('prompts/did-a-new-exam.md') and FILE_OK.match('subjects/PHY/subject.json')
    assert not FILE_OK.match('subjects/PHY/../../serve.py') and not FILE_OK.match('index.html')
    assert WRITE_UP_LIST.match('/subjects/PHY/write_up/grades.json') and not WRITE_UP_LIST.match('/subjects/../write_up/grades.json')
    args = [a for a in sys.argv[1:] if a != '--open']
    if len(args) > 1 or (args and not (args[0].isdigit() and 1024 <= int(args[0]) <= 65535)):
        sys.exit('Usage: python serve.py [port] [--open]   e.g.  python serve.py 8771')
    port = int(args[0]) if args else PORT
    url = f'http://127.0.0.1:{port}'
    try:
        # Windows: address reuse would let a second examtwin share the port with a running one, so turn it off there
        ThreadingHTTPServer.allow_reuse_address = os.name != 'nt'
        server = ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Handler, directory=str(HERE)))  # local only
    except OSError:
        if '--open' in sys.argv:
            webbrowser.open(url)   # most likely this examtwin is already running: show it
        sys.exit(f'Port {port} is busy: another examtwin or another program uses it. If it is this examtwin, open http://127.0.0.1:{port}. '
                 f'Otherwise run:  python serve.py {port + 1}')
    print(f'examtwin ({HERE}): open {url} in your browser. Keep this window open while you use it; close it (or Ctrl+C) to stop.', flush=True)
    if '--open' in sys.argv:
        webbrowser.open(url)
    server.serve_forever()
