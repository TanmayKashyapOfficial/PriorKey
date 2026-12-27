const $ = id => document.getElementById(id);
const store = {
  get(k, s = localStorage){ try { return s.getItem(k) || ""; } catch(e) { return ""; } },
  set(k, v, s = localStorage){ try { v ? s.setItem(k, v) : s.removeItem(k); } catch(e) {} }
};
let pass = store.get("pk_pass"), predicted = [];

function add(parent, tag, text){ const e = document.createElement(tag); e.textContent = text; parent.appendChild(e); return e; }
function say(id, text, bad){ $(id).textContent = text; $(id).className = bad ? "error" : ""; }
function headers(){
  const model = $("model").value === "custom" ? $("custom").value.trim() : $("model").value;
  return {"X-Pass": pass, "X-Gemini-Key": $("key").value.trim(), "X-Model": model};
}
async function api(url, options){
  const r = await fetch(url, options);
  let d = null; try { d = await r.json(); } catch(e) {}
  if (!r.ok || !d) throw new Error(d && typeof d.detail === "string" ? d.detail : "Something went wrong. Try smaller files.");
  return d;
}
const post = (url, body) => api(url, {method: "POST", body, headers: headers()});
function form(obj){ const f = new FormData(); Object.entries(obj).forEach(([k, v]) => f.append(k, v)); return f; }

async function refresh(){
  const s = await api("/api/status", {headers: {"X-Pass": pass}});
  const locked = s.payments && !s.paid;
  $("paywall").hidden = !locked; $("setup").hidden = locked;
  const b = $("badge"); b.hidden = false;
  b.className = s.paid ? "badge paid" : "badge";
  b.textContent = !s.payments ? "Free access" : s.paid ? "Paid until " + new Date(s.expires * 1000).toLocaleDateString("en-IN") : "Not paid";
  $("support").textContent = s.support ? " · Help: " + s.support : "";
}
function unlock(d){ pass = d.pass; store.set("pk_pass", pass); return refresh(); }

function loadCheckout(){
  if (window.Razorpay) return Promise.resolve();
  return new Promise((ok, no) => { const s = document.createElement("script"); s.src = "https://checkout.razorpay.com/v1/checkout.js"; s.onload = ok; s.onerror = () => no(new Error("Payment window could not load.")); document.head.appendChild(s); });
}
$("buy").onclick = async () => {
  if (!$("agree").checked) return say("paymsg", "Tick the box first.", true);
  $("buy").disabled = true; say("paymsg", "Opening payment...");
  try {
    await loadCheckout();
    const o = await post("/api/order", new FormData());
    new Razorpay({key: o.key_id, amount: o.amount, currency: "INR", order_id: o.order_id, name: "Quantum Pillar", description: "PriorKey 30-day pass",
      modal: {ondismiss(){ say("paymsg", ""); $("buy").disabled = false; }},
      handler: async res => {
        try { await unlock(await post("/api/verify", form(res))); }
        catch(e) { say("paymsg", e.message + " Your payment ID is " + res.razorpay_payment_id + ". Save it.", true); }
        $("buy").disabled = false;
      }}).open();
  } catch(e) { say("paymsg", e.message, true); $("buy").disabled = false; }
};
$("restore").onclick = async () => {
  try { await unlock(await post("/api/restore", form({payment_id: $("rid").value, contact: $("rcontact").value}))); }
  catch(e) { say("paymsg", e.message, true); }
};

function saveKey(){
  const k = $("key").value.trim(), keep = $("remember").checked;
  store.set("pk_key", keep ? k : ""); store.set("pk_key", keep ? "" : k, sessionStorage);
}
$("key").value = store.get("pk_key") || store.get("pk_key", sessionStorage);
$("remember").checked = !!store.get("pk_key");
$("key").onchange = saveKey; $("remember").onchange = saveKey;
$("forget").onclick = () => { $("key").value = ""; $("remember").checked = false; saveKey(); };
$("model").onchange = () => { $("custombox").hidden = $("model").value !== "custom"; };
$("print").onclick = () => window.print();

function show(d){
  ["topics","questions","revision","warnings","score"].forEach(i => $(i).textContent = "");
  d.topics.forEach(t => {
    const tr = add($("topics"), "tr", ""), td = add(tr, "td", t.topic);
    const bar = add(td, "div", ""); bar.className = "bar"; add(bar, "i", "").style.width = Math.min(t.score, 100) + "%";
    add(tr, "td", t.asked_in + " of " + t.total_papers); add(tr, "td", t.marks);
  });
  predicted = d.important_questions.map(q => q.question);
  d.important_questions.forEach((q, i) => { add($("questions"), "h3", (i+1) + ". " + q.question + " (" + q.marks + " marks)"); add($("questions"), "div", q.answer); add($("questions"), "small", "Source: " + q.source); });
  d.revision.forEach(s => { add($("revision"), "h3", s.heading); const ul = add($("revision"), "ul", ""); s.points.forEach(p => add(ul, "li", p)); add($("revision"), "small", "Source: " + s.source); });
  d.warnings.forEach(w => add($("warnings"), "div", w).className = "note");
  $("sampletag").hidden = !d.sample; $("tester").hidden = d.sample;
  $("result").hidden = false; $("result").scrollIntoView();
}
$("sample").onclick = async () => show(await api("/api/sample"));

$("form").onsubmit = async ev => {
  ev.preventDefault();
  if (!$("key").value.trim()) return say("msg", "Add your Gemini API key in step 1.", true);
  const size = [...$("form").querySelectorAll("input[type=file]")].flatMap(i => [...i.files]).reduce((a, f) => a + f.size, 0);
  if (size > 4 * 1024 * 1024) return say("msg", "Files are over 4 MB. Use fewer or smaller PDFs.", true);
  saveKey(); $("go").disabled = true; $("result").hidden = true; say("msg", "Reading your files. This can take a few minutes. Keep this page open.");
  try { show(await post("/api/analyse", new FormData($("form")))); say("msg", "Done. Your sheet is below."); }
  catch(e) { say("msg", e.message, true); }
  $("go").disabled = false;
};
$("testbtn").onclick = async () => {
  const file = $("hidden").files[0], out = $("score"); out.textContent = "";
  if (!file) { out.textContent = "Choose a paper first."; return; }
  $("testbtn").disabled = true; out.textContent = "Checking...";
  try {
    const d = await post("/api/test", form({hidden: file, questions: JSON.stringify(predicted)}));
    out.textContent = ""; add(out, "h3", d.percent + "% matched (" + d.got + " of " + d.total + " " + d.unit + ")");
    const ul = add(out, "ul", ""); d.matches.forEach(m => add(ul, "li", (m.covered ? "✅ " : "❌ ") + m.question));
    add(out, "small", "The AI judges the matches, so check them yourself.");
  } catch(e) { out.textContent = e.message; }
  $("testbtn").disabled = false;
};
refresh().catch(() => { $("setup").hidden = false; });
