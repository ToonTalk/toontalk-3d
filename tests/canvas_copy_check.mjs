// ToonTalk 3D, Canvas copy: when Gemini refuses the no-key call, does the page offer its own code?
// Serves the built page as a pretend Canvas frame (a blob: page on a *.usercontent.goog origin), makes every
// call to generativelanguage.googleapis.com answer 403, asks Marty one question, and checks:
//   the "A Canvas of your own" card shows, Marty names the button, nothing is logged as an error;
//   pressing the button (a real mouse press) copies, and the code offered is the page (compared with the file);
//   that code, run as a page of its own, starts the workshop and offers the very same code again;
//   the link under "How Marty thinks" opens the card without any refusal.
//   node tests/canvas_copy_check.mjs toontalk-3d.canvas.html [picture.png]      (after python build_canvas.py)
// What a real Canvas adds to this was tried by hand on 21 December 2026: there the button put the file on the
// clipboard exactly, and pasted into a second Canvas it ran with Gemini answering.
import { spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";

const built = fs.readFileSync(process.argv[2], "utf8").replace(/\r\n/g, "\n");
const pages = { built };
const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; } return h.toString(16).padStart(8, "0"); };

const server = http.createServer((req, res) => {
  const p = new URL(req.url, "http://x").pathname.replace(/^\/+/, "");
  const name = p.replace(/\.(html|src)$/, "");
  if (pages[name] === undefined) { res.writeHead(404); res.end("no"); return; }
  res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
  if (p.endsWith(".src")) res.end(pages[name]);
  else res.end("<!doctype html><meta charset=utf-8><script>fetch('/" + name + ".src').then(r => r.text()).then(t => location.replace(URL.createObjectURL(new Blob([t], { type: 'text/html' }))));</" + "script>");
});
await new Promise(r => server.listen(0, "127.0.0.1", r));
const PORT = server.address().port;
const HOST = "test.scf.usercontent.goog";

const REFUSE = `(() => {
  const real = window.fetch.bind(window);
  window.__refused = 0;
  window.fetch = (u, o) => {
    if (/generativelanguage\\.googleapis\\.com/.test(String((u && u.url) || u))) {
      window.__refused++;
      return Promise.resolve(new Response(JSON.stringify({ error: { code: 403, message: "Permission denied on the service.", status: "PERMISSION_DENIED" } }), { status: 403, headers: { "content-type": "application/json" } }));
    }
    return real(u, o);
  };
})();`;

const port = 9500 + Math.floor(Math.random() * 400);
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "tt3d-copy-check-"));
const chrome = spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", "--mute-audio", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, "--no-first-run", "--window-size=1400,900", "--enable-unsafe-swiftshader", `--host-resolver-rules=MAP ${HOST} 127.0.0.1`, `--unsafely-treat-insecure-origin-as-secure=http://${HOST}:${PORT}`, "about:blank"], { stdio: "ignore" });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let ws, id = 0, logs = [], thrown = [];
const pending = new Map();
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
const evaluate = async expression => {
  const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};
const until = async (expression, ms, what) => {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { if (await evaluate(expression)) return true; await sleep(300); }
  throw new Error("timed out waiting for " + what);
};
const press = async selector => {
  const r = JSON.parse(await evaluate(`(() => { const e = document.querySelector(${JSON.stringify(selector)}); const b = e.getBoundingClientRect(); return JSON.stringify({ x: b.x + b.width / 2, y: b.y + b.height / 2, top: document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2) === e }); })()`));
  for (const type of ["mousePressed", "mouseReleased"]) await send("Input.dispatchMouseEvent", { type, x: r.x, y: r.y, button: "left", clickCount: 1 });
  return r.top;
};
const enter = async () => {
  await until("!!document.getElementById('whoCard')", 90000, "the door card");
  await evaluate(`(() => { const c = document.getElementById('whoCard'); const i = c.querySelector('input'); i.value = 'copy check'; [...c.querySelectorAll('button')].find(b => b.textContent === 'Free play').click(); return true; })()`);
  await until("!document.getElementById('whoCard') && !!document.getElementById('martyIn')", 30000, "Marty's ask box");
  // a first visit opens the settings card over everything: leave it, as a person would
  await sleep(1200);
  await evaluate("(() => { const c = document.getElementById('settingsCard'); const b = c && [...c.querySelectorAll('button')].find(x => x.textContent.trim() === 'Into the workshop'); if (b) b.click(); return true; })()");
  await sleep(600);
};

let bad = 0;
const check = (what, ok, more = "") => { if (!ok) bad++; console.log(`   ${ok ? "ok " : "NOT"}  ${what}${more ? ": " + more : ""}`); };
try {
  let target;
  for (let i = 0; i < 60 && !target; i++) {
    await sleep(250);
    try { target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find(t => t.type === "page"); } catch {}
  }
  if (!target) throw new Error("Chrome did not start");
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); return; }
    if (m.method === "Runtime.consoleAPICalled") logs.push({ type: m.params.type, text: m.params.args.map(a => a.value ?? a.description ?? "").join(" ").slice(0, 160) });
    if (m.method === "Runtime.exceptionThrown") thrown.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text || "").slice(0, 200));
  };
  await send("Runtime.enable");
  await send("Page.enable");
  await send("Page.addScriptToEvaluateOnNewDocument", { source: REFUSE });

  console.log("\n## the built page, refused");
  await send("Page.navigate", { url: `http://${HOST}:${PORT}/built.html` });
  await enter();
  check("no card before any refusal", await evaluate("!document.getElementById('canvasCopy')"));
  await evaluate(`(() => { document.getElementById('martyIn').value = 'What is a bird for?'; document.getElementById('martyAsk').click(); return true; })()`);
  await until("window.__refused >= 3 && /would not answer/.test(document.getElementById('martyLog').textContent)", 60000, "Marty's refusal message");
  await sleep(800);
  const said = await evaluate("document.getElementById('martyLog').textContent");
  check("the page is a blob: page with no hostname", await evaluate("location.protocol === 'blob:' && location.hostname === ''"));
  check("Marty names the button", /press \u201cCopy the workshop\u2019s code\u201d at the top of this page/.test(said) && !/Copy Canvas/.test(said));
  const i = said.indexOf("would not answer");
  console.log("        Marty: ..." + said.slice(Math.max(0, i - 30), i + 430).replace(/\s+/g, " "));
  check("the card shows", await evaluate("(() => { const b = document.getElementById('canvasCopy'); if (!b) return false; const r = b.getBoundingClientRect(); return r.width > 300 && r.height > 80 && r.top >= 0 && getComputedStyle(b).display !== 'none'; })()"));
  console.log("        card: " + (await evaluate("document.getElementById('canvasCopy').innerText")).replace(/\s+/g, " "));
  const own = await evaluate("window.__TT_OWN_CODE");
  check("the code it offers is the file, character for character", own === built, own === built ? `${own.length} characters, fnv ${fnv(own)}` : (() => { let k = 0; while (k < own.length && own[k] === built[k]) k++; return `offer ${own.length} chars, file ${built.length}; first difference at ${k}: offer ${JSON.stringify(own.slice(k - 30, k + 50))} file ${JSON.stringify(built.slice(k - 30, k + 50))}`; })());
  const onTop = await press("#canvasCopyBtn");
  await sleep(600);
  const copied = await evaluate("document.getElementById('canvasCopied').textContent");
  check("the button is pressable and says it copied", onTop && /^Copied: 1\.3 MB of code/.test(copied), copied);
  await evaluate("document.getElementById('canvasCopyX').click()");
  check("the cross closes the card", await evaluate("getComputedStyle(document.getElementById('canvasCopy')).display === 'none'"));
  await evaluate(`(() => { document.getElementById('martyIn').value = 'And a nest?'; document.getElementById('martyAsk').click(); return true; })()`);
  await until("window.__refused >= 6", 60000, "a second refusal");
  await sleep(800);
  check("a second refusal does not reopen it", await evaluate("getComputedStyle(document.getElementById('canvasCopy')).display === 'none'"));
  const errors = logs.filter(l => l.type === "error");
  check("nothing logged as an error, nothing uncaught", errors.length === 0 && thrown.length === 0, `${errors.length} errors, ${thrown.length} uncaught${thrown[0] ? " (" + thrown[0] + ")" : ""}${errors[0] ? " (" + errors[0].text + ")" : ""}`);

  console.log("\n## the offered code, as a page of its own");
  pages.copy = own; logs = []; thrown = [];
  await send("Page.navigate", { url: `http://${HOST}:${PORT}/copy.html` });
  await enter();
  const again = await evaluate("window.__TT_OWN_CODE");
  check("the workshop starts from the copy, and the copy offers the same code", again === own, `${again.length} characters, fnv ${fnv(again)}`);
  check("no card until asked for", await evaluate("!document.getElementById('canvasCopy')"));
  check("the link under How Marty thinks is there", await evaluate("(() => { const a = document.getElementById('canvasCopyLink'); return !!a && !!a.closest('details') && /make a Canvas of your own/.test(a.textContent); })()"));
  await evaluate("document.getElementById('canvasCopyLink').click()");
  check("the link opens the card", await evaluate("(() => { const b = document.getElementById('canvasCopy'); return !!b && getComputedStyle(b).display !== 'none'; })()"));
  const errors2 = logs.filter(l => l.type === "error");
  check("nothing logged as an error, nothing uncaught", errors2.length === 0 && thrown.length === 0, `${errors2.length} errors, ${thrown.length} uncaught${thrown[0] ? " (" + thrown[0] + ")" : ""}`);
  if (process.argv[3]) {
    const shot = await send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(process.argv[3], Buffer.from(shot.data, "base64"));
    console.log("        picture: " + process.argv[3]);
  }
} catch (e) {
  bad++;
  console.log("FAILED: " + e.message);
  console.log("last logs: " + JSON.stringify(logs.slice(-6)));
} finally {
  try { ws && ws.close(); } catch {}
  chrome.kill();
  server.close();
  await sleep(500);
  try { fs.rmSync(profile, { recursive: true, force: true }); } catch {}
}
console.log(bad ? `\n${bad} check(s) NOT as expected` : "\nall as expected");
process.exit(bad ? 1 : 0);
