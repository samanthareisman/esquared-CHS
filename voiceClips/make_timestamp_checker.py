#!/usr/bin/env python3
"""
make_timestamp_checker.py
Starts a small local server and opens the timestamp checker in your browser.

  python3 make_timestamp_checker.py

Audition every clip that has a word-timestamp json: words light up as the audio plays, using
the same times the task uses. For each word / cue you can type a new time, or pause the audio at
the right moment and click "Set to now". "Save" writes the json back into audio/fixedVars or
audio/dynamicVars (the old file is kept once as <name>.json.bak). Ctrl-C to stop the server.
Re-upload the changed .json files to GitHub afterwards.
"""
import json
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8765


def collect():
    clips = []
    for sub in ("fixedVars", "dynamicVars"):
        d = HERE / "audio" / sub
        for j in sorted(d.glob("*.json")):
            if j.name == "manifest.json" or j.stem.endswith("-cues"):
                continue
            mp3 = j.with_suffix(".mp3")
            if not mp3.exists():
                continue
            data = json.loads(j.read_text())
            if not data:
                continue
            cues_p = j.with_name(j.stem + "-cues.json")
            cues = json.loads(cues_p.read_text()) if cues_p.exists() else {}
            clips.append({
                "name": j.stem, "src": f"audio/{sub}/{mp3.name}",
                "wordsPath": f"audio/{sub}/{j.name}", "cuesPath": f"audio/{sub}/{cues_p.name}",
                "words": data, "cues": cues,
            })
    return clips


PAGE = """<!doctype html><meta charset="utf-8"><title>Timestamp checker</title>
<style>
body{font-family:Arial,sans-serif;margin:24px;max-width:1000px}
select,button,input{font-size:16px}
#words{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0}
.w{padding:10px 14px;border:2px solid #ccc;border-radius:10px;font-size:20px}
.w.on{border-color:#f5a623;background:#fff6e0}
.w input{width:80px}
.w .b,.cue .b{font-size:12px;margin-left:4px}
.cue{padding:6px 12px;border:2px solid #ccc;border-radius:8px;margin:4px 0}
.cue.on{border-color:#c00;background:#fee}
.cue input{width:80px}
#t{font-variant-numeric:tabular-nums;font-size:22px}
#save{background:#4a90d9;color:#fff;border:0;border-radius:8px;padding:8px 18px}
#save.dirty{background:#d9534f}
#msg{margin-left:10px;color:#2a7}
</style>
<h2>Timestamp checker</h2>
<button id="prev">&larr; Prev</button> <select id="sel"></select> <button id="next">Next &rarr;</button>
<label><input type="checkbox" id="auto" checked> autoplay on change</label> <span id="pos"></span><br>
<audio id="a" controls style="width:100%;margin-top:8px"></audio>
<div>Time: <span id="t">0.00</span>s &nbsp; Offset preview (s): <input id="off" type="range" min="-0.5" max="0.5" step="0.05" value="0">
<span id="offv">0.00</span> &nbsp; <button id="save">Save</button><span id="msg"></span></div>
<div id="words"></div><div id="cues"></div>
<script>
const CLIPS = __DATA__;
const sel = document.getElementById('sel'), a = document.getElementById('a');
const wordsDiv = document.getElementById('words'), cuesDiv = document.getElementById('cues');
const off = document.getElementById('off'), saveBtn = document.getElementById('save'), msg = document.getElementById('msg');
CLIPS.forEach((c, i) => sel.add(new Option(c.name, i)));
let cur = null, dirty = false;
const r2 = x => Math.round(x * 1000) / 1000;
function setDirty(v) { dirty = v; saveBtn.classList.toggle('dirty', v); if (v) msg.textContent = ''; }
function field(value, onSet) {
  const i = document.createElement('input'); i.type = 'number'; i.step = '0.01'; i.value = value.toFixed(2);
  i.onchange = () => { onSet(r2(+i.value)); setDirty(true); };
  const b = document.createElement('button'); b.className = 'b'; b.textContent = 'now';
  b.title = 'Set to the current audio time';
  b.onclick = () => { const v = r2(a.currentTime); i.value = v.toFixed(2); onSet(v); setDirty(true); };
  const wrap = document.createElement('span'); wrap.append(i, b); return wrap;
}
function load() {
  cur = CLIPS[sel.value]; a.src = cur.src; setDirty(false);
  document.getElementById('pos').textContent = (+sel.value + 1) + ' / ' + CLIPS.length;
  wordsDiv.innerHTML = ''; cuesDiv.innerHTML = '';
  Object.entries(cur.words).sort((x, y) => x[1] - y[1]).forEach(([w, t]) => {
    const d = document.createElement('div'); d.className = 'w'; d.dataset.k = w;
    const lab = document.createElement('div'); lab.textContent = w; lab.style.cursor = 'pointer';
    lab.title = 'Play from 0.3s before this word';
    lab.onclick = () => { a.currentTime = Math.max(0, cur.words[w] - 0.3); a.play(); };
    d.append(lab, field(t, v => cur.words[w] = v));
    wordsDiv.appendChild(d);
  });
  Object.entries(cur.cues).forEach(([n, c]) => {
    const d = document.createElement('div'); d.className = 'cue'; d.dataset.k = n;
    const lab = document.createElement('b'); lab.textContent = n + '  '; lab.style.cursor = 'pointer';
    lab.onclick = () => { a.currentTime = Math.max(0, cur.cues[n].start - 0.3); a.play(); };
    d.append(lab, 'start ', field(c.start, v => cur.cues[n].start = v), ' end ', field(c.end, v => cur.cues[n].end = v));
    cuesDiv.appendChild(d);
  });
}
function go(d) {
  if (dirty && !confirm('Discard unsaved changes to this clip?')) { sel.value = CLIPS.indexOf(cur); return; }
  const n = CLIPS.length; sel.value = (+sel.value + d + n) % n; load();
  if (document.getElementById('auto').checked) { a.currentTime = 0; a.play(); }
}
sel.onchange = () => go(0);
document.getElementById('next').onclick = () => go(1);
document.getElementById('prev').onclick = () => go(-1);
document.addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
  if (e.key === 'ArrowRight') go(1);
  else if (e.key === 'ArrowLeft') go(-1);
  else if (e.key === ' ') { e.preventDefault(); a.paused ? a.play() : a.pause(); }
});
off.oninput = () => document.getElementById('offv').textContent = (+off.value).toFixed(2);
saveBtn.onclick = async () => {
  const body = { wordsPath: cur.wordsPath, words: cur.words,
                 cuesPath: Object.keys(cur.cues).length ? cur.cuesPath : null, cues: cur.cues };
  const res = await fetch('/save', { method: 'POST', body: JSON.stringify(body) });
  if (res.ok) { setDirty(false); msg.textContent = 'Saved \\u2713'; } else { msg.style.color = '#c00'; msg.textContent = 'Save failed'; }
};
(function tick() {
  const t = a.currentTime - (+off.value);
  document.getElementById('t').textContent = a.currentTime.toFixed(2);
  const ws = [...wordsDiv.children];
  let curW = null, curT = -1;
  ws.forEach(d => { const wt = cur.words[d.dataset.k]; if (t >= wt && wt >= curT) { curW = d; curT = wt; } });
  ws.forEach(d => d.classList.toggle('on', d === curW));
  [...cuesDiv.children].forEach(d => { const c = cur.cues[d.dataset.k]; d.classList.toggle('on', t >= c.start && t < c.end); });
  requestAnimationFrame(tick);
})();
load();
</script>"""


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE), **k)

    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path in ("/", "/timestamp_checker.html"):
            body = PAGE.replace("__DATA__", json.dumps(collect())).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path != "/save":
            self.send_error(404)
            return
        try:
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            for path_key, data_key in (("wordsPath", "words"), ("cuesPath", "cues")):
                rel = req.get(path_key)
                if not rel:
                    continue
                target = (HERE / rel).resolve()
                ok = target.suffix == ".json" and any(
                    target.parent == (HERE / "audio" / s).resolve() for s in ("fixedVars", "dynamicVars"))
                if not ok:
                    raise ValueError(f"refusing to write {rel}")
                bak = target.with_name(target.name + ".bak")
                if target.exists() and not bak.exists():
                    bak.write_text(target.read_text())
                target.write_text(json.dumps(req[data_key], indent=2))
                print(f"saved {rel}")
            self.send_response(200)
            self.end_headers()
        except Exception as e:
            print("save failed:", e)
            self.send_error(400, str(e))


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://localhost:{PORT}/"
    print(f"Timestamp checker running at {url}   (Ctrl-C to stop)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
