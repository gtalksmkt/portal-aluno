"""Grava cenas do portal com o Chrome headless (CDP screencast).
Uso: PYTHONPATH=<pylib> python3 record.py <cena|all> [saida_dir]
Cada cena vira <saida>/<cena>/f00000.jpg ... + frames.json (timestamps)."""
import base64, json, os, subprocess, sys, time, urllib.request, shutil
import websocket

HERE = os.path.dirname(os.path.abspath(__file__))
from scenes import SCENES  # noqa: E402

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
BASE = 'http://localhost:8790/'
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'rec')
HELPER = open(os.path.join(HERE, 'rec_helper.js'), encoding='utf-8').read()


class CDP:
    def __init__(self, ws_url):
        self.ws = websocket.create_connection(ws_url, max_size=None, timeout=120)
        self.i = 0
        self.events = []

    def send(self, method, params=None):
        self.i += 1
        self.ws.send(json.dumps({'id': self.i, 'method': method, 'params': params or {}}))
        return self.i

    def call(self, method, params=None, on_event=None):
        mid = self.send(method, params)
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get('id') == mid:
                if 'error' in msg:
                    raise RuntimeError(f'{method}: {msg["error"]}')
                return msg.get('result', {})
            if on_event:
                on_event(msg)


def record(name, sc, port=9333):
    prof = os.path.join(HERE, '.chrome-prof-rec')
    shutil.rmtree(prof, ignore_errors=True)
    w, h, dpr = sc['size']
    proc = subprocess.Popen([CHROME, '--headless=new', f'--remote-debugging-port={port}', f'--user-data-dir={prof}',
                             '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--mute-audio',
                             f'--window-size={w},{h}', f'--force-device-scale-factor={dpr}', '--force-color-profile=srgb', 'about:blank'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try:
                tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json'))
                page = next(t for t in tabs if t['type'] == 'page')
                break
            except Exception:
                time.sleep(0.25)
        c = CDP(page['webSocketDebuggerUrl'])
        c.call('Page.enable'); c.call('Runtime.enable')
        mobile = sc.get('mobile', False)
        if mobile:
            c.call('Emulation.setDeviceMetricsOverride', {'width': w, 'height': h, 'deviceScaleFactor': dpr, 'mobile': True})
            c.call('Emulation.setTouchEmulationEnabled', {'enabled': True, 'maxTouchPoints': 5})
        slow = sc.get('slow', 2)
        preset = json.dumps({**sc.get('preset', {}), 'slow': slow})
        c.call('Page.addScriptToEvaluateOnNewDocument', {'source': f'window.__REC_PRESET={preset};\n' + HELPER})
        c.call('Page.navigate', {'url': BASE + sc.get('url', '')})
        time.sleep(sc.get('settle', 2.6))
        c.call('Animation.enable'); c.call('Animation.setPlaybackRate', {'playbackRate': 1 / slow})
        if sc.get('setup'):
            c.call('Runtime.evaluate', {'expression': f'(async()=>{{const R=window.REC;{sc["setup"]}}})()', 'awaitPromise': True})
            time.sleep(0.4)

        d = os.path.join(OUT, name)
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        frames = []

        def on_event(msg):
            if msg.get('method') == 'Page.screencastFrame':
                p = msg['params']
                fn = f'f{len(frames):05d}.jpg'
                with open(os.path.join(d, fn), 'wb') as f:
                    f.write(base64.b64decode(p['data']))
                frames.append({'f': fn, 't': p['metadata']['timestamp']})
                c.send('Page.screencastFrameAck', {'sessionId': p['sessionId']})

        c.call('Animation.enable')
        c.call('Animation.setPlaybackRate', {'playbackRate': 1 / slow})
        c.call('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': sc.get('maxw', w * dpr), 'maxHeight': sc.get('maxh', h * dpr), 'everyNthFrame': 1})
        t_start = time.time()
        res = c.call('Runtime.evaluate', {'expression': f'(async()=>{{const R=window.REC;R.cursor();{sc["script"]}}})()', 'awaitPromise': True, 'timeout': 120000}, on_event)
        if res.get('exceptionDetails'):
            print(f'  !! {name}: erro no script:', json.dumps(res['exceptionDetails'])[:400], flush=True)
        # captura mais um pouco para fechar a cena
        end = time.time() + sc.get('tail', 0.6) * slow
        c.ws.settimeout(0.1)
        while time.time() < end:
            try:
                on_event(json.loads(c.ws.recv()))
            except websocket.WebSocketTimeoutException:
                pass
        c.ws.settimeout(120)
        c.call('Page.stopScreencast', {}, on_event)
        dur = time.time() - t_start
        json.dump({'frames': frames, 'size': [w * dpr, h * dpr], 'dur': dur, 'slow': slow}, open(os.path.join(d, 'frames.json'), 'w'))
        print(f'{name}: {len(frames)} frames, {dur:.1f}s')
    finally:
        proc.terminate()
        try:
            proc.wait(5)
        except Exception:
            proc.kill()


if __name__ == '__main__':
    which = sys.argv[1]
    names = list(SCENES) if which == 'all' else which.split(',')
    for n in names:
        record(n, SCENES[n])
