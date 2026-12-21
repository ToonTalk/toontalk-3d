# Builds toontalk-3d.canvas.html -- the workshop as a GEMINI CANVAS page, with
# Marty thinking on Gemini with NO KEY (Ken, 7 December 2026).
#
#   python build_canvas.py        reads toontalk-3d.html (the release)
#
# Gemini Canvas runs a pasted page in a frame on <id>.scf.usercontent.goog, as
# a blob: document (so location.hostname is empty; test location.origin). A
# call from that frame to generativelanguage.googleapis.com with an EMPTY key
# is carried on the Google account of whoever is using the Canvas -- signed
# in, in Chrome (measured in Nano Chat, Harness Kit and Ant Colony Lab,
# Nov-Dec 2026; Edge does not carry it, and a signed-out visitor gets a 403).
# Which model names answer that way changes: gemini-3-flash-preview,
# gemini-2.5-flash-preview-09-2025 and gemini-2.5-flash did on 6 December,
# and gemini-2.5-flash-image paints. So Marty tries them in turn and keeps the
# first that answers.
#
# What the build does, on top of what build_chat_artifact.py does (three.js
# from jsDelivr, the module minified with terser):
#
#   the pack     is IN the page, gzipped and base64 (about 630 KB): a Canvas
#                has no file to drop, and its frame is no place to count on a
#                fetch of the site. The loader inflates it before the module
#                starts, exactly where the chat build's drop screen would be.
#   Marty        gets a brain called "canvas": Gemini, no key. It is the
#                default; Claude-with-no-key (an artifact's), the model built
#                into the browser (the Canvas frame is not allowed it) and a
#                model in this browser (gigabytes, through a frame) leave the
#                list. A key for Claude, ChatGPT or Gemini still works.
#   Draw         paints with gemini-2.5-flash-image, no key, when the brain is
#                the Canvas one; the turtle still draws if it will not.
#   links        to the manual, the gallery and the Infinity activities go to
#                the site, since the Canvas frame has no files beside it. And
#                where the release names the Canvas share link, this copy
#                names the versions page (a copy cannot know its own link).
#   the console  logs errors as warnings: Gemini shows a red "Couldn't run
#                your code" box for every console.error, handled or not.
#
# The output is not committed (.gitignore): paste it into a Canvas's Code view.
import io, os, re, json, base64, gzip, subprocess, sys, shutil, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'toontalk-3d.html')
OUT = os.path.join(HERE, 'toontalk-3d.canvas.html')
MODELS = ['robot_v4.glb', 'dusty_v11.glb', 'mimi_v1.glb']
THREE_VERSION = '0.185.0'
PACK_FORMAT = 'toontalk-3d-pack-2'

s = io.open(SRC, encoding='utf-8').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, ('expected %d, found %d: %s' % (n, s.count(a), a[:90]))
    s = s.replace(a, b)


# THIS COPY CANNOT NAME ITS OWN LINK. A Canvas share link is a snapshot, made
# after the paste, and every new share is a new link -- so the link the
# release names (in the manual Marty reads, and in the note a Claude artifact
# shows) would always be the one before. Here both point at the versions page,
# which carries whichever link is current.
VERSIONS = 'toontalk.github.io/toontalk-3d/versions.html#canvas'
assert len(re.findall(r'share\.gemini\.google/\w+', s)) == 2, 'expected the Canvas link twice in the release'
s = re.sub(r'share\.gemini\.google/\w+', VERSIONS, s)


def block(id_):
    m = re.search(r'<script type="text/plain" id="%s"([^>]*)>(.*?)</script>(<!-- /%s -->)?' % (id_, id_), s, re.S)
    assert m, id_ + ' block not found'
    return m.group(0), m.group(2), m.group(1)


# ---------------------------------------------------------------- Marty's Canvas brain
rep("""  here: { label: 'Claude \\u2014 no key, in a Claude artifact', say: 'Claude, keylessly',""",
    """  // GEMINI WITH NO KEY, in Gemini Canvas (build_canvas.py): the account of
  // whoever is using the Canvas carries the call. The model box takes a name;
  // empty, the names in CANVAS_MODELS are tried in turn.
  canvas: { label: 'Gemini \\u2014 no key, here in Gemini Canvas', say: 'Gemini, keylessly',
            model: '', keyless: true },
  here: { label: 'Claude \\u2014 no key, in a Claude artifact', say: 'Claude, keylessly',""")

rep("""const martyProv = () => localStorage.getItem('tt3d.marty-provider')
  || (hasAiHook() ? 'here' : 'claude');""",
    """const martyProv = () => localStorage.getItem('tt3d.marty-provider') || 'canvas';""")

rep("""function martyBrainText() {
  const p = martyProv();""", """function martyBrainText() {
  const p = martyProv();
  if (p === 'canvas') {
    return 'Gemini with no key at all \\u2014 on the Google account of whoever is using this Canvas'
      + (canvasGood ? ' (' + canvasGood + ')' : '') + '. It needs you signed in to Google, in Chrome';
  }""")

rep("""let brainStandIn = null;""", """let brainStandIn = null;
// THE CANVAS BRAIN: Gemini, no key, the first of these names that answers
// (kept for next time). No abort signal: the Canvas carries the call by
// message to the page around it, and a signal does not survive that.
const CANVAS_MODELS = ['gemini-3-flash-preview', 'gemini-2.5-flash-preview-09-2025', 'gemini-2.5-flash'];
let canvasGood = null;
// A Canvas page is a blob: document: its location.hostname is EMPTY, in the
// chat and on a shared link alike (seen 21 December 2026, when the hostname
// test here made Marty say he was not in a Canvas). Its origin still names the
// frame, https://<id>.scf.usercontent.goog.
const inCanvas = () => /usercontent\\.goog(:\\d+)?$/.test(location.origin);
async function canvasThink(sys, q, history = martyHistory) {
  const contents = [
    ...history.filter(m => m && m.content).map(m => ({ role: m.role === 'user' ? 'user' : 'model', parts: [{ text: String(m.content) }] })),
    { role: 'user', parts: [{ text: q }] },
  ];
  const body = JSON.stringify({ system_instruction: { parts: [{ text: sys }] }, contents });
  const typed = (localStorage.getItem('tt3d.marty-model.canvas') || '').trim();
  const names = [...new Set([typed, canvasGood, ...CANVAS_MODELS].filter(Boolean))];
  let last = '';
  for (const name of names) {
    let res;
    try {
      res = await fetch('https://generativelanguage.googleapis.com/v1beta/models/' + encodeURIComponent(name)
        + ':generateContent?key=', { method: 'POST', headers: { 'content-type': 'application/json' }, body });
    } catch (e) { last = 'the call never left the page'; continue; }
    if (!res.ok) { last = name + ' said ' + res.status + apiWhy(await res.text()); continue; }
    let data = null;
    try { data = await res.json(); } catch (e) { last = name + ' answered with something that was not an answer'; continue; }
    const text = (data?.candidates?.[0]?.content?.parts || []).filter(p2 => !p2.thought).map(p2 => p2.text || '').join('');
    if (!text.trim()) { last = name + ' gave an empty answer'; continue; }
    if (canvasGood !== name) { canvasGood = name; if (typeof martyModeLine === 'function') martyModeLine(); }
    return text;
  }
  throw new Error(last.replace(/[.\\s]+$/, '') + (inCanvas()
    ? '. Gemini with no key answers only someone signed in to Google, using Chrome. If that is you, Gemini is refusing this shared link for your account: press Copy Canvas at the bottom of the Gemini page for a copy of your own, where it answers (on a link you made yourself, open the Canvas from your own chat)'
    : '. Gemini with no key works only inside Gemini Canvas'));
}""")

rep("""  const prov = martyProv();
  if (prov === 'here') return await hereThink(sys, q, history, cap);""",
    """  const prov = martyProv();
  if (prov === 'canvas') return await canvasThink(sys, q, history);
  if (prov === 'here') return await hereThink(sys, q, history, cap);""")

rep("""      : martyProv() === 'nano'
      ? 'The little brain inside ' + BUILTIN.browser""",
    """      : martyProv() === 'canvas'
      ? 'Gemini, with no key, would not answer \\u2014 ' + (e.message || e)
        + '. My phrasebook it is; the demonstrations are all still real.'
      : martyProv() === 'nano'
      ? 'The little brain inside ' + BUILTIN.browser""")

# the choices: the Canvas brain first; the three that cannot work here go
rep("""  + '<option value="here">Claude \\u2014 no key, in a Claude artifact</option>'""",
    """  + '<option value="canvas">Gemini \\u2014 no key, here in Gemini Canvas</option>'
  + '<option value="here">Claude \\u2014 no key, in a Claude artifact</option>'""")
rep("""  const showProv = () => {
    provEl.value = martyProv();""", """  // GEMINI CANVAS: Claude-with-no-key is an artifact's, the frame is not
  // allowed the browser's built-in model, and a model in this browser is
  // gigabytes through a frame -- the Canvas brain stands in for all three
  for (const v of ['here', 'nano', 'local']) provEl.querySelector('option[value="' + v + '"]')?.remove();
  if (['here', 'nano', 'local'].includes(localStorage.getItem('tt3d.marty-provider'))) localStorage.setItem('tt3d.marty-provider', 'canvas');
  const showProv = () => {
    provEl.value = martyProv();""")
rep("""  + 'choose one. <b>' + BUILTIN.model + '</b>""",
    """  + 'choose one. Here in Gemini Canvas, <b>Gemini needs no key</b> for anyone signed in to Google (in Chrome): '
  + 'it is the first choice below, and Draw paints with it too. Elsewhere, <b>' + BUILTIN.model + '</b>""")

# Draw paints with the Canvas brain too
rep("""const canPaint = () => { const p2 = martyProv(); return (p2 === 'openai' || p2 === 'gemini') && !!martyKeyOf(p2); };""",
    """const canPaint = () => { const p2 = martyProv(); return p2 === 'canvas' || (p2 === 'openai' || p2 === 'gemini') && !!martyKeyOf(p2); };""")
rep("""    const url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key='
      + encodeURIComponent(key);""",
    """    const url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key='
      + (prov === 'canvas' ? '' : encodeURIComponent(key));""")

# the keyless brain counts as a brain: the hand-by-words switch and run comments
rep("""  if (p === 'nano') return !!nanoAPI();
  if (p === 'local') return !!navigator.gpu;""",
    """  if (p === 'canvas') return true;
  if (p === 'nano') return !!nanoAPI();
  if (p === 'local') return !!navigator.gpu;""")
rep("""  return p2 === 'nano' || p2 === 'here' || (p2 === 'local'""",
    """  return p2 === 'canvas' || p2 === 'nano' || p2 === 'here' || (p2 === 'local'""")
rep("""    note.textContent = 'Moving your hand by words needs a brain: give one a key under “How Marty thinks” on Marty’s card, and a switch appears here.';""",
    """    note.textContent = 'Moving your hand by words needs a brain: pick one under “How Marty thinks” on Marty’s card, and a switch appears here.';""")

# the companion pages are on the site
rep("""        || /claudeusercontent\\.com$/.test(location.hostname))""",
    """        || /claudeusercontent\\.com$/.test(location.hostname)
        || /usercontent\\.goog(:\\d+)?$/.test(location.origin))""")

# ---------------------------------------------------------------- the pack, in the page
pack = {'format': PACK_FORMAT, 'three': THREE_VERSION, 'models': {}}
for name in MODELS:
    pack['models'][name] = base64.b64encode(io.open(os.path.join(HERE, name), 'rb').read()).decode('ascii')
manual_tag, manual_text, _ = block('martyManual')
puzzles_tag, puzzles_text, puzzles_attrs = block('puzzleSet')
pack['manual'] = manual_text.strip()
pack['puzzles'] = puzzles_text.strip()
pack['puzzlesGzip'] = 'data-gzip' in puzzles_attrs
packed = base64.b64encode(gzip.compress(json.dumps(pack).encode('utf-8'), compresslevel=9, mtime=0)).decode('ascii')
print('  the pack, gzipped, in the page: %d KB' % (len(packed) // 1024))
s = s.replace(manual_tag, '<!-- martyManual: in the pack below -->')
s = s.replace(puzzles_tag, '<!-- puzzleSet: in the pack below -->')

# ---------------------------------------------------------------- three.js from jsDelivr
rep('"three": "https://unpkg.com/three@%s/build/three.module.js",' % THREE_VERSION,
    '"three": "https://cdn.jsdelivr.net/npm/three@%s/build/three.module.js",' % THREE_VERSION)
rep('"three/addons/": "https://unpkg.com/three@%s/examples/jsm/"' % THREE_VERSION,
    '"three/addons/": "https://cdn.jsdelivr.net/npm/three@%s/examples/jsm/"' % THREE_VERSION)

# ---------------------------------------------------------------- the module waits for the pack, minified
m = re.search(r'<script type="module">\n(import \* as THREE from \'three\';.*?)</script>', s, re.S)
assert m, 'module not found'
module_src = m.group(1).replace("import * as THREE from 'three';",
    "import * as THREE from 'three';\nawait window.__TT_PACK_READY;", 1)


def minify(src):
    tmp = tempfile.mkdtemp()
    inp, outp = os.path.join(tmp, 'app.mjs'), os.path.join(tmp, 'app.min.mjs')
    io.open(inp, 'w', encoding='utf-8').write(src)
    terser = shutil.which('terser') or os.path.join(HERE, 'node_modules', '.bin', 'terser' + ('.cmd' if os.name == 'nt' else ''))
    cmd = [terser] if os.path.exists(terser) else ['npx', '--yes', 'terser@5']
    if os.name == 'nt' and cmd[0] == 'npx':
        cmd[0] = 'npx.cmd'
    r = subprocess.run(cmd + [inp, '--module', '--compress', '--mangle', '--comments', 'false', '-o', outp],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit('terser failed:\n' + r.stderr)
    out = io.open(outp, encoding='utf-8').read()
    shutil.rmtree(tmp, ignore_errors=True)
    return out


print('minifying the module (%d KB)...' % (len(module_src.encode('utf-8')) // 1024))
module_min = minify(module_src)
print('  -> %d KB' % (len(module_min.encode('utf-8')) // 1024))
s = s[:m.start(1)] + module_min + '\n' + s[m.end(1):]

LOADER = r'''<script>
// GEMINI CANVAS shows its red "Couldn't run your code" box whenever a page
// logs with console.error -- even trouble the workshop handles and explains
// itself, such as a no-key call that Gemini refused (Ken saw the box on the
// shared link, 21 December 2026). console.warn and console.info raise nothing
// there (tried in a Canvas the same day), and an error nobody catches still
// shows the box. So in this copy, what the workshop logs as an error is
// logged as a warning.
console.error = console.warn.bind(console);
</script>
<script>
// The pack -- the characters' models, Marty's manual, the puzzle set -- rides
// in this page, gzipped, and is put where the app looks for it before the
// module starts (it waits on window.__TT_PACK_READY).
(function () {
  var PACK = '__PACK__';
  var el = document.getElementById('loading');
  var plant = function (id, text, gz) {
    var old = document.getElementById(id);
    if (old) old.remove();
    var sc = document.createElement('script');
    sc.type = 'text/plain'; sc.id = id;
    if (gz) sc.dataset.gzip = '1';
    sc.textContent = text;
    document.head.appendChild(sc);
  };
  window.__TT_PACK_READY = (function () {
    var bin = atob(PACK), bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).text()
      .then(function (text) {
        var data = JSON.parse(text);
        window.__TT_MODELS = data.models;
        plant('martyManual', data.manual, false);
        plant('puzzleSet', data.puzzles, !!data.puzzlesGzip);
      })
      .catch(function (e) {
        if (el) el.textContent = 'The workshop could not unpack itself: ' + ((e && e.message) || e);
        throw e;
      });
  })();
})();
</script>
'''.replace('__PACK__', packed)
anchor = '<script type="importmap">'
assert s.count(anchor) == 1
s = s.replace(anchor, LOADER + anchor)

io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote %s (%.0f KB)' % (os.path.basename(OUT), os.path.getsize(OUT) / 1024))
print('\nPaste it into a Gemini Canvas: Code view, select all, paste, then Preview.')
