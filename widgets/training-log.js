// Training log widget for Scriptable (free on the App Store).
// Small: calories left ring. Medium: ring + macros + streak. Lock Screen: ring, or calories + protein left.
// Widget parameter (optional, long-press the widget > Edit Widget > Parameter): "protein" shows protein left in the ring instead of calories.
// First run in the Scriptable app asks you to sign in. Only a sign-in token is kept, in Scriptable's Keychain.

const SUPA = { url: "https://ukhqxjkvxwuopcmkkjno.supabase.co", key: "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InVraHF4amt2eHd1b3BjbWtram5vIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTc4NDIzMjMsImV4cCI6MjExMzQxODMyM30.ZVhR5O4w82KFY9f1QzZBzdqTugsevFmB1061txqHRvo" };
const APP = "https://llcmultum-del.github.io/training-app/";
const KC = "tlog.refresh";
const C = { brand: new Color("#6f58e0"), carb: new Color("#1fb57a"), fat: new Color("#f08a24"), ring: new Color("#e9e7f0"), ink: Color.dynamic(new Color("#111016"), new Color("#f5f4f8")), mut: Color.dynamic(new Color("#6e6a7c"), new Color("#9c98ab")), bg: Color.dynamic(new Color("#ffffff"), new Color("#1c1b21")), over: new Color("#e5484d") };

// ---------- sign in ----------
async function auth(body, grant) {
  const r = new Request(SUPA.url + "/auth/v1/token?grant_type=" + grant);
  r.method = "POST"; r.headers = { apikey: SUPA.key, "Content-Type": "application/json" }; r.body = JSON.stringify(body);
  const j = await r.loadJSON();
  if (!j.access_token) throw new Error(j.msg || j.error_description || "Sign-in failed");
  Keychain.set(KC, j.refresh_token);
  return j;
}
async function session() {
  if (Keychain.contains(KC)) {
    try { return await auth({ refresh_token: Keychain.get(KC) }, "refresh_token"); } catch (e) { Keychain.remove(KC); }
  }
  if (config.runsInWidget) return null;
  const a = new Alert(); a.title = "Sign in to Training log"; a.message = "Use the same email and password as the app.";
  a.addTextField("Email"); a.addSecureTextField("Password"); a.addAction("Sign in"); a.addCancelAction("Cancel");
  if ((await a.present()) === -1) return null;
  return await auth({ email: a.textFieldValue(0).trim(), password: a.textFieldValue(1) }, "password");
}
async function rows(s, q) {
  const r = new Request(SUPA.url + "/rest/v1/records?select=coll,id,data&deleted=is.false&" + q);
  r.headers = { apikey: SUPA.key, Authorization: "Bearer " + s.access_token };
  return await r.loadJSON();
}

// ---------- same math as the app ----------
const pad = n => String(n).padStart(2, "0");
const ymd = d => d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
const WU = { g: 1, oz: 28.3495 }, VU = { ml: 1, floz: 29.5735, cup: 236.588, tbsp: 14.7868, tsp: 4.92892 };
function mult(e) { const q = +e.q || 0, u = e.u || "s", sv = e.serv || {}; if (u === "s") return q; if (WU[u]) return sv.g ? q * WU[u] / sv.g : q; if (VU[u]) return sv.ml ? q * VU[u] / sv.ml : q; return q; }
function totals(items) { const t = { k: 0, p: 0, c: 0, f: 0 }; (items || []).forEach(e => { const m = mult(e), per = e.per || {}; for (const k in t) t[k] += (per[k] || 0) * m; }); return t; }
function monday(d) { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); return x; }
function streak(sessions, plan) {
  const days = Math.max(1, Math.min(7, Math.round(+(plan && plan.days)) || 5)), goal = Math.max(1, Math.min(7, +(plan && plan.min) || Math.min(3, days)));
  const done = new Set(sessions.filter(s => s.act || (s.items || []).some(i => (i.sets || []).some(x => x.d))).map(s => s.date));
  const cnt = m => { let n = 0; const d = new Date(m); for (let i = 0; i < 7; i++) { if (done.has(ymd(d))) n++; d.setDate(d.getDate() + 1); } return n; };
  const mon = monday(new Date()), now = cnt(mon); let st = now >= goal ? 1 : 0; const m = new Date(mon);
  for (let i = 0; i < 520; i++) { m.setDate(m.getDate() - 7); if (cnt(m) >= goal) st++; else break; }
  return { streak: st, now, goal };
}

// ---------- drawing ----------
function ring(size, frac, color, lineW) {
  const d = new DrawContext(); d.size = new Size(size, size); d.opaque = false; d.respectScreenScale = true;
  const r = size / 2 - lineW / 2, cx = size / 2, cy = size / 2, dot = (a, c) => { const x = cx + r * Math.sin(a), y = cy - r * Math.cos(a); d.setFillColor(c); d.fillEllipse(new Rect(x - lineW / 2, y - lineW / 2, lineW, lineW)); };
  for (let i = 0; i < 360; i += 1.5) dot(i * Math.PI / 180, C.ring);
  const end = Math.max(0, Math.min(1, frac)) * 360;
  for (let i = 0; i <= end; i += 1) dot(i * Math.PI / 180, color);
  return d.getImage();
}
function txt(stack, s, size, color, weight) { const t = stack.addText(s); t.font = weight === "b" ? Font.boldSystemFont(size) : weight === "s" ? Font.semiboldSystemFont(size) : Font.systemFont(size); t.textColor = color; t.lineLimit = 1; t.minimumScaleFactor = 0.6; return t; }
const fmt = n => Math.round(n).toLocaleString("en-US");

function ringBlock(parent, size, left, goal, label, color) {
  const z = parent.addStack(); z.size = new Size(size, size); z.backgroundImage = ring(size, goal ? 1 - Math.max(0, left) / goal : 0, left < 0 ? C.over : color, Math.round(size * 0.085));
  z.layoutVertically(); z.centerAlignContent();
  const a = z.addStack(); a.addSpacer(); txt(a, fmt(Math.abs(left)), size * 0.24, C.ink, "b"); a.addSpacer();
  const b = z.addStack(); b.addSpacer(); txt(b, left < 0 ? "Over" : label, size * 0.11, C.mut); b.addSpacer();
}
function macro(parent, name, val, goal, color, w) {
  const s = parent.addStack(); s.layoutVertically(); s.spacing = 3;
  const top = s.addStack(); txt(top, name, 11, C.mut, "s"); top.addSpacer(); txt(top, fmt(val) + " / " + fmt(goal) + " g", 11, C.ink);
  const d = new DrawContext(); d.size = new Size(w, 6); d.opaque = false; d.respectScreenScale = true;
  const p = new Path(); p.addRoundedRect(new Rect(0, 0, w, 6), 3, 3); d.addPath(p); d.setFillColor(C.ring); d.fillPath();
  const fw = Math.max(6, Math.min(1, goal ? val / goal : 0) * w); const q = new Path(); q.addRoundedRect(new Rect(0, 0, fw, 6), 3, 3); d.addPath(q); d.setFillColor(color); d.fillPath();
  s.addImage(d.getImage()).imageSize = new Size(w, 6);
}

// ---------- build ----------
async function build() {
  const fam = config.widgetFamily || "medium", w = new ListWidget(); w.url = APP + "#food"; if (!fam.startsWith("accessory")) w.backgroundColor = C.bg;
  let s = null; try { s = await session(); } catch (e) { if (!config.runsInWidget) { const a = new Alert(); a.title = "Couldn't sign in"; a.message = e.message; a.addAction("OK"); await a.present(); } }
  if (!s) { w.setPadding(12, 12, 12, 12); txt(w, "Training log", 14, C.ink, "s"); w.addSpacer(4); txt(w, "Open Scriptable and run this script to sign in.", 12, C.mut).lineLimit = 3; return w; }

  const today = ymd(new Date()), mon = ymd(monday(new Date(Date.now() - 400 * 864e5)));
  const [fd, st, ss] = await Promise.all([rows(s, "coll=eq.food&id=eq." + today), rows(s, "coll=eq.settings"), rows(s, "coll=eq.sessions&id=gte." + mon)]);
  const S = (st[0] && st[0].data) || {}, F = S.food || {}, G = { k: +F.k || 2000, p: +F.p || 150, c: +F.c || 200, f: +F.f || 65 };
  const T = totals(fd[0] && fd[0].data && fd[0].data.items), K = streak(ss.map(r => r.data || {}), S.plan);
  const protein = (args.widgetParameter || "").toLowerCase().startsWith("p");
  const left = protein ? G.p - T.p : G.k - T.k, goal = protein ? G.p : G.k, lab = protein ? "g protein left" : "Remaining", col = protein ? C.brand : C.fat;
  w.refreshAfterDate = new Date(Date.now() + 15 * 60 * 1000);

  if (fam === "accessoryCircular") { const z = w.addStack(); z.size = new Size(60, 60); z.backgroundImage = ring(60, goal ? 1 - Math.max(0, left) / goal : 0, Color.white(), 6); z.layoutVertically(); z.centerAlignContent(); const a = z.addStack(); a.addSpacer(); txt(a, fmt(left), 15, Color.white(), "b"); a.addSpacer(); return w; }
  if (fam === "accessoryInline") { txt(w, fmt(G.k - T.k) + " cal left · " + K.streak + " wk streak", 12, Color.white()); return w; }
  if (fam === "accessoryRectangular") { txt(w, fmt(G.k - T.k) + " cal left", 15, Color.white(), "b"); txt(w, fmt(Math.max(0, G.p - T.p)) + " g protein left", 12, Color.white()); txt(w, K.now + " of " + K.goal + " workouts · " + K.streak + " wk streak", 11, Color.white()); return w; }

  if (fam === "small") {
    w.setPadding(10, 10, 10, 10);
    const r = w.addStack(); r.addSpacer(); ringBlock(r, 104, left, goal, lab, col); r.addSpacer();
    w.addSpacer(6);
    const b = w.addStack(); b.centerAlignContent(); b.addSpacer();
    const f = b.addImage(SFSymbol.named("fork.knife").image); f.imageSize = new Size(13, 13); f.tintColor = C.brand; b.addSpacer(4); txt(b, fmt(T.k), 13, C.ink, "s");
    b.addSpacer(12);
    const fl = b.addImage(SFSymbol.named("flame.fill").image); fl.imageSize = new Size(13, 13); fl.tintColor = K.streak ? C.fat : C.mut; b.addSpacer(4); txt(b, String(K.streak), 13, C.ink, "s");
    b.addSpacer();
    return w;
  }

  // medium and large
  w.setPadding(14, 16, 14, 16);
  const row = w.addStack(); row.centerAlignContent(); ringBlock(row, 118, left, goal, lab, col); row.addSpacer(16);
  const right = row.addStack(); right.layoutVertically(); right.spacing = 8;
  const head = right.addStack(); head.centerAlignContent(); txt(head, fmt(T.k) + " of " + fmt(G.k) + " cal", 13, C.ink, "s"); head.addSpacer();
  const fl = head.addImage(SFSymbol.named("flame.fill").image); fl.imageSize = new Size(13, 13); fl.tintColor = K.streak ? C.fat : C.mut; head.addSpacer(3); txt(head, String(K.streak), 13, C.ink, "s");
  macro(right, "Protein", T.p, G.p, C.brand, 160); macro(right, "Carbs", T.c, G.c, C.carb, 160); macro(right, "Fat", T.f, G.f, C.fat, 160);
  txt(right, K.now + " of " + K.goal + " workouts this week", 11, C.mut);
  return w;
}

const widget = await build();
if (config.runsInWidget) Script.setWidget(widget); else await widget.presentMedium();
Script.complete();
