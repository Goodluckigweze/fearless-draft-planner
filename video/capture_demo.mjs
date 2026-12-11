// Screen capture of the draft board with visible mouse interaction.
// Serves the exact deployed board files locally (the build machine
// browser cannot reach GitHub Pages through its proxy; the files are
// byte identical to the live site, verified by diff before capture).
// Frames land in /tmp/skyvideo2/frames with scene markers in markers.json.
import { spawn } from 'child_process';
import fs from 'fs';

const OUT = '/tmp/skyvideo2/frames';
fs.mkdirSync(OUT, { recursive: true });
for (const f of fs.readdirSync(OUT)) fs.unlinkSync(OUT + '/' + f);

const server = spawn('python3', ['-m', 'http.server', '8792', '--directory', '/tmp/liveboard'], { stdio: 'ignore' });
const chrome = spawn(process.env.HOME + '/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome',
  ['--headless=new', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=9224',
   '--window-size=1920,1080', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
await sleep(800);
let targets;
for (let i = 0; i < 50; i++) {
  try { targets = await (await fetch('http://127.0.0.1:9224/json')).json(); break; }
  catch { await sleep(200); }
}
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map();
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } };
const send = (method, params = {}) => new Promise(res => { const i = ++id; pending.set(i, res); ws.send(JSON.stringify({ id: i, method, params })); });
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });

async function ev(expr) {
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300));
  return r.result?.result?.value;
}

// frame recorder, about 8 fps
let frame = 0, recording = false, t0 = 0;
const frameTimes = [];
async function recordLoop() {
  while (recording) {
    const start = Date.now();
    try {
      const shot = await Promise.race([send('Page.captureScreenshot', { format: 'jpeg', quality: 62 }), sleep(2500).then(() => null)]);
      if (!shot) continue;
      const name = OUT + '/f' + String(frame).padStart(5, '0') + '.jpg';
      fs.writeFileSync(name, Buffer.from(shot.result.data, 'base64'));
      frameTimes.push((start - t0) / 1000);
      frame++;
    } catch {}
    const wait = 167 - (Date.now() - start);
    if (wait > 0) await sleep(wait);
  }
}

let mouse = { x: 960, y: 540 };
async function moveTo(x, y, ms = 350) {
  const steps = Math.max(4, Math.round(ms / 40));
  const sx = mouse.x, sy = mouse.y;
  for (let i = 1; i <= steps; i++) {
    const px = sx + (x - sx) * i / steps, py = sy + (y - sy) * i / steps;
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: px, y: py });
    await sleep(ms / steps);
  }
  mouse = { x, y };
}
async function clickAt(x, y, ms = 350) {
  await moveTo(x, y, ms);
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 });
  await sleep(45);
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 });
  await sleep(80);
}
async function rectOf(expr) {
  return await ev(`(()=>{const e=${expr}; if(!e) return null; e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};})()`);
}
async function clickEl(expr, ms = 350) {
  const p = await rectOf(expr);
  if (!p) throw new Error('not found: ' + expr);
  await clickAt(p.x, p.y, ms);
}
const byId = i => `document.getElementById('${i}')`;
async function clearSearch() {
  await ev(`document.getElementById('search').focus(); document.getElementById('search').select();`);
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Backspace', code: 'Backspace', windowsVirtualKeyCode: 8 });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Backspace', code: 'Backspace', windowsVirtualKeyCode: 8 });
  await sleep(150);
}
async function pickChampion(name, fast = false) {
  await clickEl(byId('search'), fast ? 130 : 300);
  await send('Input.insertText', { text: name });
  await sleep(fast ? 200 : 420);
  await clickEl(`document.querySelector('.tile[data-name="${name.replace(/"/g, '').replace(/'/g, "\\'")}"]')`, fast ? 140 : 320);
  await clickEl(byId('search'), 90);
  await clearSearch();
}
async function scrollTo(y, ms = 900) {
  await ev(`window.scrollTo({top:${y},behavior:'smooth'})`);
  await sleep(ms);
}

await send('Page.navigate', { url: 'http://127.0.0.1:8792/' });
await sleep(2500);
await ev(`(() => {
  const c = document.createElement('div');
  c.id = 'fake-cursor';
  c.style.cssText = 'position:fixed;z-index:99999;width:22px;height:22px;pointer-events:none;left:960px;top:540px;';
  c.innerHTML = '<svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 1 L19 11 L11 13 L8 21 Z" fill="#fff" stroke="#000" stroke-width="1.6"/></svg>';
  document.body.appendChild(c);
  addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; });
})()`);

const markers = [];
function mark(scene) { markers.push({ scene, t: (Date.now() - t0) / 1000 }); console.log('scene', scene, markers[markers.length - 1].t.toFixed(1)); }

t0 = Date.now(); recording = true;
const loop = recordLoop();

// Scene 0, problem and profile tiles, narration 18.5s
mark(0);
await sleep(2200);
await scrollTo(520, 1500); await sleep(2400);
await clickEl(byId('search'), 500);
await send('Input.insertText', { text: 'Ahri' });
await sleep(3000);
await moveTo(700, 620, 700); await sleep(2600);
await clearSearch();
await scrollTo(0, 1300); await sleep(2200);

// Scene 1, setup, 13.3s
mark(1);
await clickEl(`document.querySelector('[data-bo="5"]')`, 500);
await clickEl(byId('team-blue'), 450);
await clickEl(byId('act-pick'), 450);
await clickEl(`document.querySelector('[data-role="mid"]')`, 550);
await sleep(1500);
await clickEl(byId('search'), 450);
await send('Input.insertText', { text: 'Jinx' });
await sleep(2200);
await clearSearch();
await clickEl(`document.querySelector('[data-role=""]')`, 450);
await sleep(1100);

// Scene 2, game 1 draft, 14.4s
mark(2);
for (const n of ['Aatrox', 'Sejuani', 'Ahri', "Kai'Sa", 'Nautilus']) await pickChampion(n, true);
await clickEl(byId('team-red'), 300);
for (const n of ["K'Sante", 'Vi', 'Azir', 'Ashe', 'Rakan']) await pickChampion(n, true);
await scrollTo(0, 900); await sleep(700);
console.log('g1 status', await ev(`document.getElementById('status').innerText`));

// Scene 3, finish and refusal, 13.8s
mark(3);
await clickEl(byId('finish'), 600);
await sleep(1800);
console.log('after finish', await ev(`document.getElementById('status').innerText + ' | ' + document.getElementById('message').innerText`));
await clickEl(byId('team-blue'), 400);
await pickChampion('Ahri');
await sleep(1800);
console.log('refusal', await ev(`document.getElementById('message').innerText`));
await scrollTo(0, 900); await sleep(2200);

// Scene 4, game 2 draft and depth forecast, 12.2s narration
mark(4);
for (const n of ['Ornn', 'Lee Sin', 'Orianna', 'Jinx', 'Leona']) await pickChampion(n, true);
await clickEl(byId('team-red'), 250);
for (const n of ['Ambessa', 'Xin Zhao', 'Taliyah', 'Ezreal', 'Alistar']) await pickChampion(n, true);
await scrollTo(0, 800);
await clickEl(byId('finish'), 500);
await sleep(800);
await moveTo(1690, 430, 700); await sleep(2600);
console.log('g3 status', await ev(`document.getElementById('status').innerText`));
console.log('depth', await ev(`document.getElementById('depth').innerText.slice(0,400)`));

// Scene 5, recommendations with counter and synergy reasons, 14.1s
mark(5);
await clickEl(byId('team-blue'), 400);
await moveTo(1690, 820, 800); await sleep(3200);
await scrollTo(430, 1300); await sleep(3200);
await moveTo(1690, 620, 700); await sleep(2600);
await scrollTo(0, 1200); await sleep(1400);
await clickEl(byId('save-local'), 450);
await sleep(900);
console.log('saved before data scene', await ev(`document.getElementById('message').innerText`));
console.log('recs', await ev(`document.getElementById('rec-picks').innerText.slice(0,500)`));

// Scene 6, data layer real engine output, 20.0s
mark(6);
const dataLayer = fs.readFileSync('/tmp/skyvideo2/data_layer.txt', 'utf8');
await ev(`document.body.innerHTML = '<div style="max-width:1500px;margin:44px auto;padding:0 50px;font-family:Georgia,serif;color:#e6edf3">' +
 '<p style="color:#d4a017;letter-spacing:3px;font-family:sans-serif;font-weight:700">FEARLESS ENGINE DATA LAYER, REAL OUTPUT</p>' +
 '<h1 style="font-size:50px">Profiles, matchups, exhaustion forecast</h1>' +
 '<pre style="white-space:pre-wrap;font-size:24px;line-height:1.5;font-family:ui-monospace,monospace">' +
 ${JSON.stringify(dataLayer)}.replace(/&/g,'&amp;').replace(/</g,'&lt;') + '</pre></div>'; window.scrollTo(0,0);`);
await sleep(5200);
await scrollTo(620, 2400); await sleep(5200);
await scrollTo(1240, 2400); await sleep(5200);
await scrollTo(1860, 2400); await sleep(3400);

// Scene 7, browser save load and validation refusal, 12.3s narration
mark(7);
await send('Page.navigate', { url: 'http://127.0.0.1:8792/' });
await sleep(2200);
await ev(`(() => {
  const c = document.createElement('div');
  c.id = 'fake-cursor';
  c.style.cssText = 'position:fixed;z-index:99999;width:22px;height:22px;pointer-events:none;left:960px;top:540px;';
  c.innerHTML = '<svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 1 L19 11 L11 13 L8 21 Z" fill="#fff" stroke="#000" stroke-width="1.6"/></svg>';
  document.body.appendChild(c);
  addEventListener('mousemove', e => { c.style.left = e.clientX + 'px'; c.style.top = e.clientY + 'px'; });
  const saved = JSON.parse(localStorage.getItem('fearless-series') || 'null');
  window.__hadSave = !!saved;
})()`);
console.log('had save from capture state', await ev(`window.__hadSave`));
await clickEl(byId('load-local'), 600);
await sleep(1600);
console.log('loaded', await ev(`document.getElementById('message').innerText + ' | ' + document.getElementById('status').innerText`));
await clickEl(byId('save-local'), 500);
await sleep(1200);
await clickEl(byId('reset-series'), 500);
await sleep(1400);
await clickEl(byId('load-local'), 500);
await sleep(1800);
console.log('restored', await ev(`document.getElementById('message').innerText + ' | ' + document.getElementById('status').innerText`));
await clickEl(`document.querySelector('details.transfer summary')`, 500);
await sleep(700);
await clickEl(byId('export-json'), 500);
await sleep(1200);
await ev(`(() => { const t = document.getElementById('series-json');
  const data = JSON.parse(t.value); data.current.blue_picks = ['Ahri'];
  t.value = JSON.stringify(data, null, 2); })()`);
await sleep(900);
await clickEl(byId('import-json'), 500);
await sleep(2200);
console.log('tamper refusal', await ev(`document.getElementById('message').innerText`));
await scrollTo(0, 900); await sleep(1600);

// Scene 8, credits and live address, 17.3s
mark(8);
await ev(`(() => {
  const b = document.createElement('div');
  b.style.cssText = 'position:fixed;left:0;right:0;bottom:150px;z-index:99998;text-align:center;';
  b.innerHTML = '<span style="background:#d4a017;color:#111;font:700 40px sans-serif;padding:16px 34px;border-radius:12px">goodluckigweze.github.io/fearless-draft-planner</span>';
  document.body.appendChild(b);
})()`);
await moveTo(960, 300, 800); await sleep(5200);
await scrollTo(420, 1800); await sleep(4600);
await scrollTo(0, 1500); await sleep(4200);

recording = false;
await loop;
markers.push({ scene: 'end', t: (Date.now() - t0) / 1000 });
fs.writeFileSync('/tmp/skyvideo2/markers.json', JSON.stringify({ markers, frameTimes }, null, 1));
console.log('frames', frame, 'duration', markers[markers.length - 1].t.toFixed(1));
ws.close(); chrome.kill(); server.kill();
