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
#   its own code is what the page offers when Gemini will not answer: a
#                "Copy the workshop's code" button and four steps to a Canvas
#                of the reader's own (Ken, 21 December 2026). See the end.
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
  // REFUSED IN A CANVAS: the way out is a Canvas the reader makes, so the page
  // offers its own code and the steps (ttCanvasCopyOffer, in the last script).
  if (inCanvas() && !canvasOffered && window.ttCanvasCopyOffer) { canvasOffered = true; window.ttCanvasCopyOffer(); }
  throw new Error(last.replace(/[.\\s]+$/, '') + (inCanvas()
    ? '. Gemini with no key answers only someone signed in to Google, using Chrome. If that is you, Gemini is refusing this shared link for your account: press \\u201cCopy the workshop\\u2019s code\\u201d at the top of this page and follow the steps beside it for a Canvas of your own, where it answers'
    : '. Gemini with no key works only inside Gemini Canvas'));
}
let canvasOffered = false;""")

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
  + 'it is the first choice below, and Draw paints with it too. If it will not answer you here, '
  + '<a href="#" id="canvasCopyLink" onclick="ttCanvasCopyOffer();return false" style="color:#7fd4ff">make a Canvas of your own</a>, '
  + 'where it does. Elsewhere, <b>' + BUILTIN.model + '</b>""")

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

# ---------------------------------------------------------------- the page hands over its own code
# Gemini refuses the no-key call on a shared link for some Google accounts
# (Ken's own, 20-21 December 2026: the same account is answered in a Canvas it
# made itself, and his second account is answered on the link). Google's help
# speaks of a Copy Canvas button on a shared page; neither account saw one. So
# the way out is the reader's own Canvas, and the page gives them what to put
# in it: its code, on the clipboard, with the steps beside the button.
#   The code is far too long for Gemini to write out again from a message
#   (Nib's 134 KB took it two and a half minutes), so the steps go by the
#   Canvas's Code view, which takes a paste of any size.
#   A Canvas page cannot fetch itself (a blob: page: "Failed to fetch"), so
#   the last script reads the page back from the DOM while it is still as the
#   file wrote it, from between marks (Gemini adds parts of its own outside
#   them). navigator.clipboard is closed to the frame by permissions policy;
#   document.execCommand('copy') inside the press put 1.4 MB on the clipboard
#   exactly (all three tried in a Canvas, 21 December 2026).
NOTE = ('<!-- ToonTalk 3D, the copy for Gemini Canvas (https://toontalk.github.io/toontalk-3d/versions.html#canvas). '
        'To run it: in a Gemini chat choose Canvas and ask for a hello page; in that Canvas press Code, '
        'select all, paste this whole file, and press Preview. -->\n')
# Read back from the DOM, the page's markup comes out the way a browser writes
# it: each tag on one line, characters rather than numbered references. So the
# file writes it that way to begin with, and the code the button copies is
# this file, character for character (tests/canvas_copy_check.mjs, in a pretend Canvas,
# says where they differ if a change to the release's markup breaks that; the
# copy still works then, it only stops matching the file).
m0 = s.index('<body>\n')
m1 = s.index('<script>', m0)
def as_browser(tag):
    t = re.sub(r'\s*\n\s*', ' ', tag.group(0))
    name = re.match(r'<[a-zA-Z][\w-]*', t).group(0)
    # an attribute with no value (selected, hidden) is written back as selected=""
    return name + re.sub(r'(\s+)([^\s"\'=<>/]+)(=("[^"]*"|\'[^\']*\'|[^\s>]*))?',
                         lambda a: a.group(1) + a.group(2) + (a.group(3) or '=""'), t[len(name):])


markup = re.sub(r'<[a-zA-Z][^<>]*>', as_browser, s[m0:m1])
KEEP = {38: '&amp;', 60: '&lt;', 62: '&gt;', 160: '&nbsp;'}
markup = re.sub(r'&#x([0-9a-fA-F]+);', lambda t: KEEP.get(int(t.group(1), 16), chr(int(t.group(1), 16))), markup)
markup = re.sub(r'&#([0-9]+);', lambda t: KEEP.get(int(t.group(1)), chr(int(t.group(1)))), markup)
s = s[:m0] + markup + s[m1:]

rep('<head>\n', '<head>\n<!--tt:code-->\n' + NOTE)
rep('</head>\n', '<!--/tt:code-->\n</head>\n')
rep('<body>\n', '<body>\n<!--tt:code-->\n')
OWN = r'''<script id="ttOwnCode">
// THE WORKSHOP'S OWN CODE, read back before anything on the page has changed,
// for "Copy the workshop's code": what a reader pastes into a Canvas of their
// own when Gemini will not answer them on this one (see build_canvas.py).
(function () {
  var A = '<!--' + 'tt:code-->', Z = '<!--/' + 'tt:code-->', END = '<' + '/script>';
  var h = document.head.innerHTML, b = document.body.innerHTML;
  var h0 = h.indexOf(A), h1 = h.indexOf(Z), b0 = b.indexOf(A), b1 = b.lastIndexOf(END);
  var tag = function (t) { return '<' + t + '>'; };   // written apart, so this script holds no tag of the page's frame
  window.__TT_OWN_CODE = h0 < 0 || h1 < h0 || b0 < 0 || b1 < b0 ? ''
    : [tag('!doctype html'), tag('html lang="en"'), tag('head'), h.slice(h0, h1 + Z.length), tag('/head'),
       tag('body'), b.slice(b0, b1 + END.length), tag('/body'), tag('/html'), ''].join('\n');
  var bar = null;
  window.ttCanvasCopyOffer = function () {
    if (!bar) {
      var btn = 'border:none;border-radius:8px;color:#e6ecf7;padding:6px 10px;cursor:pointer;font:inherit';
      bar = document.createElement('div');
      bar.id = 'canvasCopy'; bar.className = 'card';
      bar.style.cssText = 'top:64px;left:50%;transform:translateX(-50%);z-index:60;width:min(560px,92vw);font-size:13px;line-height:1.45';
      bar.innerHTML = '<button type="button" id="canvasCopyX" title="Close" style="float:right;background:none;margin:-4px -6px 0 8px;font-size:18px;' + btn + '">\u00d7</button>'
        + '<b>A Canvas of your own</b>'
        + '<div style="margin-top:4px">Gemini is not answering on this page. For someone signed in to Google, in Chrome, it answers in a Canvas they made themselves. To make yours:</div>'
        + '<ol style="margin:8px 0 2px 20px;padding:0">'
        + '<li><button type="button" id="canvasCopyBtn" style="background:#2f6b4f;' + btn + '">Copy the workshop\u2019s code</button> <span id="canvasCopied" style="color:#97a2b3"></span></li>'
        + '<li style="margin-top:4px">Start a new Gemini chat, choose <b>Canvas</b>, and ask for \u201ca hello page\u201d.</li>'
        + '<li>In the Canvas it makes, press <b>Code</b>, select all of it, and paste.</li>'
        + '<li>Press <b>Preview</b>: the workshop, with Gemini answering.</li></ol>';
      document.body.appendChild(bar);
      bar.querySelector('#canvasCopyX').onclick = function () { bar.style.display = 'none'; };
      bar.querySelector('#canvasCopyBtn').onclick = function () {
        var code = window.__TT_OWN_CODE, ok = false;
        if (code) {
          var ta = document.createElement('textarea');
          ta.value = code; ta.setAttribute('readonly', '');
          ta.style.cssText = 'position:fixed;top:0;left:0;width:1px;height:1px;opacity:0';
          document.body.appendChild(ta); ta.select();
          try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
          ta.remove();
        }
        var said = bar.querySelector('#canvasCopied');
        said.style.color = ok ? '#6ee7a8' : '#f0a091';
        said.textContent = ok ? 'Copied: ' + (code.length / 1e6).toFixed(1) + ' MB of code. Now steps 2 to 4.'
          : 'The copy did not get through here. Try Chrome on a computer.';
      };
    }
    bar.style.display = '';
  };
})();
</script>
'''
rep('</body>\n', OWN + '</body>\n')
for mark, times in (('<!--tt:code-->', 2), ('<!--/tt:code-->', 1), ('<head>', 1), ('</head>', 1), ('<body>', 1), ('</body>', 1), ('</html>', 1)):
    assert s.count(mark) == times, 'expected %s %d time(s), found %d' % (mark, times, s.count(mark))

io.open(OUT, 'w', encoding='utf-8').write(s)
print('wrote %s (%.0f KB)' % (os.path.basename(OUT), os.path.getsize(OUT) / 1024))
print('\nPaste it into a Gemini Canvas: Code view, select all, paste, then Preview.')
