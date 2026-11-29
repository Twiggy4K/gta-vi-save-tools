# GTA VI Story Workbench modifications, 2026 Twiggy4K.
# GNU GPL v3 with Save Garage's additional terms in NOTICE; see LICENSE.
"""Local-file edition. Reuses the attributed Save Garage engine; never contacts a console or service."""
import base64
import hashlib
import io
import json
import os
import re
import secrets
import struct
import sys
import threading
import time
import zipfile
from pathlib import Path, PurePosixPath
from http.server import ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'engine'))
os.environ['SAVEGARAGE_DESKTOP'] = '0'
import app
import money
import savedit

VERSION = '0.11.0-desktop-preview.3'
DESKTOP_TOKEN = os.environ.get('STORY_WORKBENCH_DESKTOP_TOKEN', '')
PORT = int(os.environ.get('STORY_WORKBENCH_PORT', '7285'))
TOKEN = secrets.token_hex(32)
STORE = ROOT / 'private-workbench'
MAX_SAVE, MAX_UPLOAD, MAX_EXPANDED = 8*1024*1024, 32*1024*1024, 128*1024*1024
SARC = re.compile(r'SARC\d{4,6}\Z')
LOCAL = {'source': None, 'entries': {}, 'slotEntries': {}, 'outputs': [], 'inputHash': None}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def validate_jsav(b):
    """Bound index ranges and decode every indexed JSON block before calling feature readers."""
    if not 16 <= len(b) <= MAX_SAVE or b[:4] != b'JSAV':
        if b[:4] == b'ASAV':
            raise ValueError('ASAV is still game-encoded. Decode the game layer first; container decryption alone is not enough.')
        raise ValueError('Choose a decoded JSAV save or ZIP containing decoded SARC files.')
    if struct.unpack_from('<I', b, 4)[0] != 3:
        raise ValueError('Unsupported JSAV version')
    n = sum(struct.unpack_from('<II', b, 8))
    if not 1 <= n <= 512 or 16+20*n > len(b):
        raise ValueError('Invalid JSAV index')
    end, ids = 16+20*n, set()
    for i in range(n):
        ident, _, _, at, length = struct.unpack_from('<IIIII', b, 16+20*i)
        if ident in ids or at < end or length < 2 or at+length > len(b):
            raise ValueError('Overlapping, duplicate or out-of-range JSAV section')
        ids.add(ident)
        value = json.loads(b[at:at+length])
        if not isinstance(value, dict):
            raise ValueError('Unsupported JSAV section root')
        end = at+length
    return n

def unpack_upload(b, filename):
    """Read bounded ZIP entries in memory; never extract archive paths to disk."""
    if not isinstance(b, bytes) or not b or len(b) > MAX_UPLOAD:
        raise ValueError('Input must be between 1 byte and 32 MiB')
    entries, slots = {}, []
    if b[:2] == b'PK':
        total = 0
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            if len(z.infolist()) > 512:
                raise ValueError('Too many ZIP entries')
            folded = set()
            for info in z.infolist():
                name = info.filename
                p = PurePosixPath(name)
                if not name or '\\' in info.orig_filename or '\x00' in info.orig_filename or p.is_absolute() or ':' in name or '..' in p.parts or name.casefold() in folded:
                    raise ValueError('Unsafe or duplicate ZIP path')
                folded.add(name.casefold())
                if info.flag_bits & 1 or ((info.external_attr >> 16) & 0o170000) == 0o120000:
                    raise ValueError('Encrypted entries and symbolic links are unsupported')
                total += info.file_size
                if info.file_size > 64*1024*1024 or total > MAX_EXPANDED:
                    raise ValueError('Expanded ZIP exceeds 128 MiB limit')
                content = z.read(info)  # also verifies CRC
                entries[name] = content
                if SARC.fullmatch(p.name) or p.name == 'memory.dat':
                    validate_jsav(content)
                    slots.append((name, content))
    else:
        validate_jsav(b)
        name = Path(filename).name
        if not (SARC.fullmatch(name) or name == 'memory.dat'):
            name = 'SARC0000'
        entries[name] = b
        slots.append((name, b))
    if not 1 <= len(slots) <= 32:
        raise ValueError('Choose an export containing 1 to 32 decoded SARC saves or memory.dat.')
    if len({PurePosixPath(n).name for n, _ in slots}) != len(slots):
        raise ValueError('Duplicate slot names: import one save export at a time.')
    return entries, slots

def import_upload(b, filename):
    entries, slots = unpack_upload(b, filename)
    # All format and feature discovery succeeds before replacing the current session.
    prepared = []
    for name, raw in slots:
        info = money.scan(raw)
        prepared.append((name, raw, info, savedit.ammo(savedit.section(raw, money.SEC_INV))))
    STORE.mkdir(exist_ok=True)
    session = STORE / ('session-' + secrets.token_hex(12))
    session.mkdir()
    (session / 'original-upload.bin').write_bytes(b)
    rows, slot_entries = [], {}
    for i, (name, raw, info, ammo) in enumerate(prepared):
        d = session / ('slot-'+str(i)); d.mkdir()
        inner = PurePosixPath(name).name
        (d / inner).write_bytes(raw)
        file = 'sdimg_sce_sdmemory' if inner == 'memory.dat' else 'sdimg_SAVEDATA'+inner
        rows.append({'file':file, 'inner':inner, 'subtitle':inner, 'revision':digest(raw), 'dir':str(d),
                     'account':'', 'items':info['items'], 'ledger':info['ledger'], 'ammo':ammo,
                     'bankObservation':info.get('bankObservation'),
                     'frozenFunds':info.get('frozenFunds', []),
                     'modified':False, 'changes':[], 'applied':None})
        slot_entries[file] = name
    LOCAL.update(source=b, entries=entries, slotEntries=slot_entries, outputs=[], inputHash=digest(b))
    app.STATE.update(console=None, paired=False, session=str(session), user=None, entryId=secrets.token_hex(8),
                     title='Local decoded files', fileCount=len(rows), slots=rows, skipped=[], users=[], readyToUpload=False)
    app.CACHE.clear()
    app.JOB.update(status='idle', kind=None, stage=None, log=[], error=None)
    return public_state()

def public_state():
    s = app.public_state()
    s.update(localMode=True, version=VERSION, garlic=None, update=None, canQuit=True, outputs=list(LOCAL['outputs']),
             capabilities={'money':True,'ammo':True,'guns':True,'stats':True,'completion':True,'world':True,
                           'raw':True,'vehicleOwnershipWriter':False,'consoleTransfer':False,'onlineProcessing':False})
    return s

def build_export(edits_by_slot):
    """Apply the requested drafts to original bytes once. No partial export on feature failure."""
    entries = dict(LOCAL['entries'])
    manifests = []
    for file, edits in edits_by_slot.items():
        slot = app.slot_by_file(file)
        if slot is None:
            raise ValueError('Unknown slot')
        original = app.slot_bytes(slot)
        if digest(original) != slot['revision']:
            raise ValueError('Original snapshot changed; reopen the input')
        out, changes = savedit.apply(original, edits)
        blocks = validate_jsav(out)
        entries[LOCAL['slotEntries'][file]] = out
        manifests.append({'slot':slot['inner'], 'inputHash':digest(original), 'outputHash':digest(out),
                          'indexedBlocks':blocks, 'changed':out != original, 'changes':changes,
                          'gameplayAcceptanceVerified':False})
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, raw in entries.items():
            z.writestr(name, raw)
    return stream.getvalue(), manifests

def patch_local(slot_file, edits, additional=None):
    app.stage('patching')
    requests = {s['file']:s['applied'] for s in app.STATE['slots'] if s.get('applied') is not None}
    requests[slot_file] = edits
    requests.update(additional or {})
    data, manifests = build_export(requests)
    out_id = secrets.token_hex(12)
    folder = Path(app.STATE['session']) / ('export-'+out_id); folder.mkdir()
    (folder / 'edited-decoded-save.zip').write_bytes(data)
    manifest = {'version':VERSION,'engine':'Save Garage 3b75acabfef0e00d122a3f82bea7bb74b68670de',
                'sourceHash':LOCAL['inputHash'], 'outputHash':digest(data),'originalUnchanged':True,
                'gameEncodingAndContainerEncryptionStillRequired':True, 'consoleRestorationPerformed':False,
                'slots':manifests}
    (folder / 'manifest.json').write_text(json.dumps(manifest, indent=2), 'utf-8')
    with app.LOCK:
        for file, choices in requests.items():
            slot = app.slot_by_file(file)
            slot.update(modified=True, applied=choices, changes=app.summarize(next(x['changes'] for x in manifests if x['slot']==slot['inner'])))
        LOCAL['outputs'].append({'id':out_id,'file':'edited-decoded-save.zip','changedSlots':sum(x['changed'] for x in manifests)})
        app.STATE['readyToUpload'] = False
    app.stage('local_export_ready')

class H(app.H):
    server_version = 'StoryWorkbench'

    def _local_only(self):
        if self.client_address[0] != '127.0.0.1':
            return False
        host = self.headers.get('Host', '')
        if host not in ('127.0.0.1:'+str(PORT),'localhost:'+str(PORT)):
            return False
        origin = self.headers.get('Origin')
        return origin is None or origin in ('http://127.0.0.1:'+str(PORT),'http://localhost:'+str(PORT))

    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        super().end_headers()

    def do_GET(self):
        if not self._local_only():
            return self._send(403, {'error':'forbidden'})
        url = urlsplit(self.path)
        if url.path == '/api/desktop/ready':
            if not DESKTOP_TOKEN or not secrets.compare_digest(self.headers.get('X-Workbench-Desktop',''), DESKTOP_TOKEN):
                return self._send(403, {'error':'forbidden'})
            return self._send(200, {'ready':True,'version':VERSION})
        if url.path == '/':
            body = (app.UI / 'index.html').read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('Set-Cookie','workbench='+TOKEN+'; HttpOnly; SameSite=Strict; Path=/')
            self.end_headers(); self.wfile.write(body)
            return
        if url.path == '/api/state':
            return self._send(200, public_state())
        if url.path == '/api/local/export':
            q = parse_qs(url.query)
            ident = (q.get('id') or [''])[0]
            if not any(x['id']==ident for x in LOCAL['outputs']):
                return self._send(404, {'error':'not_found'})
            kind = (q.get('kind') or ['zip'])[0]
            name = 'manifest.json' if kind=='manifest' else 'edited-decoded-save.zip'
            raw = (Path(app.STATE['session']) / ('export-'+ident) / name).read_bytes()
            self.send_response(200)
            self.send_header('Content-Type','application/json' if kind=='manifest' else 'application/zip')
            self.send_header('Content-Disposition','attachment; filename="'+name+'"')
            self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-store')
            self.end_headers(); self.wfile.write(raw)
            return
        return super().do_GET()

    def do_POST(self):
        if self._local_only() and urlsplit(self.path).path == '/api/desktop/stop':
            if not DESKTOP_TOKEN or not secrets.compare_digest(self.headers.get('X-Workbench-Desktop',''), DESKTOP_TOKEN):
                return self._send(403, {'error':'forbidden'})
            with app.LOCK:
                if app.JOB['status']=='running':
                    return self._send(409, {'error':'busy'})
                self._send(200, {'ok':True})
                threading.Thread(target=self.server.shutdown,daemon=True).start()
                return
        if not self._local_only() or ('workbench='+TOKEN) not in self.headers.get('Cookie','').split('; ') or self.headers.get('X-Workbench-Request')!='1':
            return self._send(403, {'error':'forbidden'})
        try:
            n = int(self.headers.get('Content-Length','0'))
            if n < 2 or n > 45*1024*1024:
                raise ValueError('Request exceeds local import limit')
            body = json.loads(self.rfile.read(n), parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Non-finite numbers are not supported')))
            if not isinstance(body, dict):
                raise ValueError('Expected an object')
            route = urlsplit(self.path).path
            with app.LOCK:
                if app.JOB['status']=='running':
                    raise ValueError('An export is running; wait for it to finish')
                if route == '/api/local/stop':
                    self._send(200, {'ok':True})
                    threading.Thread(target=self.server.shutdown,daemon=True).start()
                    return
                if route == '/api/local/import':
                    if not isinstance(body.get('data'),str) or not isinstance(body.get('name'),str):
                        raise ValueError('Choose a local file')
                    data = base64.b64decode(body['data'], validate=True)
                    return self._send(200, import_upload(data,body['name']))
                if route == '/api/local/reset':
                    for s in app.STATE['slots']:
                        s.update(modified=False,applied=None,changes=[])
                    return self._send(200, public_state())
                if route == '/api/patch-many':
                    items = body.get('items')
                    if body.get('sessionId') != app.STATE['entryId'] or body.get('acknowledgeExperimental') is not True:
                        raise ValueError('Review the current experimental export first')
                    if not isinstance(items,list) or not 1 <= len(items) <= 32:
                        raise ValueError('Choose 1 to 32 saves')
                    requests = {}
                    for item in items:
                        if not isinstance(item,dict): raise ValueError('Invalid save request')
                        selected = app.slot_by_file(item.get('slot',''))
                        if not selected or item.get('sourceHash') != selected['revision'] or selected['file'] in requests:
                            raise ValueError('Unknown, duplicate or changed save')
                        requests[selected['file']] = app.patch_edits(item)
                    first = next(iter(requests))
                    return self._send(200, {'job':app.start_job('patch',lambda:patch_local(first,requests[first],requests))})
                if route == '/api/copy-edits':
                    import copyedits
                    source = app.slot_by_file(body.get('from',''))
                    targets = body.get('to')
                    if not source or body.get('sessionId') != app.STATE['entryId'] or body.get('sourceHash') != source['revision']:
                        raise ValueError('Source changed; reopen the save')
                    if not isinstance(targets,list) or not 1 <= len(targets) <= 32 or len(set(targets)) != len(targets):
                        raise ValueError('Choose unique target saves')
                    edits = app.patch_edits(body.get('edits') or {})
                    results = {}
                    for target in targets:
                        selected = app.slot_by_file(target)
                        if not selected or target == source['file']: raise ValueError('Invalid target save')
                        try:
                            translated, skipped = copyedits.translate(app.slot_bytes(source),app.slot_bytes(selected),edits)
                            results[target] = {'edits':translated,'count':copyedits.count(translated),'skipped':skipped}
                        except money.SaveError as e:
                            results[target] = {'error':str(e)}
                    return self._send(200,{'results':results})
                slot = app.slot_by_file(body.get('slot') or body.get('file') or '')
                if slot is None:
                    raise ValueError('Open a decoded save first')
                if route == '/api/preview':
                    return self._send(200, app.completion_preview(slot,body))
                if route == '/api/stunt-edits':
                    ids = [i for i in (body.get('groups') or []) if i in {g[0] for g in savedit.STUNT_GROUPS}]
                    return self._send(200, {'edits':savedit.stunt_edits(savedit.section(app.slot_bytes(slot),money.SEC_STAT),ids)})
                if route == '/api/patch':
                    if body.get('sessionId') != app.STATE['entryId'] or body.get('sourceHash') != slot['revision']:
                        raise ValueError('Source changed; reopen the save')
                    if body.get('acknowledgeExperimental') is not True:
                        raise ValueError('Review the experimental export notice first')
                    edits = app.patch_edits(body)
                    if not edits:
                        raise ValueError('Choose at least one edit')
                    return self._send(200, {'job':app.start_job('patch',lambda:patch_local(slot['file'],edits))})
            return self._send(403, {'error':'local_only','detail':'Console, sign-in, update and network operations are disabled in this local edition.'})
        except (ValueError,KeyError,money.SaveError,zipfile.BadZipFile) as e:
            return self._send(400, {'error':'bad_request','detail':str(e)[:300]})
        except Exception as e:
            return self._send(400, {'error':'local_error','detail':type(e).__name__+': '+str(e)[:200]})

def main():
    app.DATA = STORE
    app.BIND = '127.0.0.1'
    app.PORT = PORT
    # No bootstrap, updater thread, saved login, discovery, service calls or console listeners.
    server = ThreadingHTTPServer(('127.0.0.1',PORT),H)
    server.daemon_threads = True
    server.timeout = 30
    print('GTA VI Story Workbench: http://127.0.0.1:'+str(PORT),flush=True)
    print('Modified Save Garage edition. Local files only; Ctrl+C stops the service.',flush=True)
    if '--open' in sys.argv:
        import webbrowser
        webbrowser.open('http://127.0.0.1:'+str(PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == '__main__':
    main()
