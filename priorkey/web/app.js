const $ = id => document.getElementById(id);
const store = {
  get(k, s = localStorage){ try { return s.getItem(k) || ""; } catch(e) { return ""; } },
  set(k, v, s = localStorage){ try { v ? s.setItem(k, v) : s.removeItem(k); } catch(e) {} }
};
let pass = store.get("pk_pass"), predicted = [], latest = null;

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

function localDate(date){
  const y = date.getFullYear(), m = String(date.getMonth() + 1).padStart(2, "0"), d = String(date.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}
const savedExamDate = store.get("pk_exam_date");
if (savedExamDate) $("exam-date").value = savedExamDate;
else { const d = new Date(); d.setDate(d.getDate() + 14); $("exam-date").value = localDate(d); }
$("daily-minutes").value = store.get("pk_daily_minutes") || "30";
$("exam-date").onchange = () => { store.set("pk_exam_date", $("exam-date").value); if (latest) renderPlan(latest.topics); };
$("daily-minutes").onchange = () => { store.set("pk_daily_minutes", $("daily-minutes").value); if (latest) renderPlan(latest.topics); };

function readProgress(){
  try { return JSON.parse(store.get("pk_review_progress") || "{}"); } catch(e) { return {}; }
}
function writeProgress(progress){ store.set("pk_review_progress", JSON.stringify(progress)); }
function dayStart(){ const d = new Date(); d.setHours(0, 0, 0, 0); return d.getTime(); }
function labelDate(timestamp){ return new Date(timestamp).toLocaleDateString("en-IN", {weekday:"short", day:"numeric", month:"short"}); }
function questionFor(topic){
  const q = (latest && latest.important_questions || []).find(item => item.topic.toLowerCase() === topic.toLowerCase());
  return q ? q.question : `Explain ${topic} from memory, then check your notes for gaps.`;
}
function renderPlan(topics){
  const progress = readProgress(), today = dayStart();
  const sorted = [...topics];
  const due = sorted.filter(t => progress[t.topic] && progress[t.topic].nextAt <= today);
  const focus = due[0] || sorted[0];
  if (!focus) return;
  const state = progress[focus.topic];
  $("focus-topic").textContent = focus.topic;
  $("focus-evidence").textContent = `${focus.distinct_papers} distinct papers · ${focus.question_appearances} question appearances · ${focus.marks} marks · ${focus.distinct_years} known years. ${focus.evidence_quality.replaceAll("_", " ")}.`;
  $("focus-action").textContent = `Recall prompt: ${questionFor(focus.topic)}`;
  $("focus-state").textContent = due.length ? "Due for another look" : state ? "Next priority" : "Today’s recall";
  $("complete-review").dataset.topic = focus.topic;
  const minutes = Number($("daily-minutes").value || 30);
  $("focus-foot").textContent = `Set aside ${Math.min(minutes, 30)} minutes. Try the answer without notes, then check it against your material. Revisit after 1, 3 and 7 days.`;

  const examValue = $("exam-date").value;
  if (examValue) {
    const exam = new Date(`${examValue}T00:00:00`), days = Math.ceil((exam.getTime() - today) / 86400000);
    $("exam-countdown").textContent = days < 0 ? `Exam date passed · ${exam.toLocaleDateString("en-IN", {day:"numeric", month:"short"})}` : days === 0 ? "Exam day · keep the review light" : `${days} days to exam · ${minutes} min planned each day`;
  } else $("exam-countdown").textContent = `${minutes} minutes planned each day`;

  const scheduled = Object.entries(progress).filter(([topic, item]) => item.nextAt > today && topics.some(t => t.topic === topic)).sort((a,b) => a[1].nextAt - b[1].nextAt).slice(0,3);
  $("next-reviews").textContent = scheduled.length ? scheduled.map(([topic, item]) => `${labelDate(item.nextAt)} · ${topic}`).join("\n") : "Mark a review complete and your next return date will appear here.";
  $("next-reviews").style.whiteSpace = "pre-line";
}
$("complete-review").onclick = () => {
  const topic = $("complete-review").dataset.topic, progress = readProgress(), previous = progress[topic];
  const stage = previous ? Math.min(previous.stage + 1, 2) : 0;
  const intervals = [1, 3, 7];
  progress[topic] = {stage, nextAt: dayStart() + intervals[stage] * 86400000};
  writeProgress(progress);
  renderPlan(latest.topics);
};
$("reset-progress").onclick = () => { writeProgress({}); if (latest) renderPlan(latest.topics); };

function show(d){
  ["topics","questions","revision","warnings","score"].forEach(i => $(i).textContent = "");
  latest = d;
  d.topics.forEach(t => {
    const tr = add($("topics"), "tr", ""), topicCell = add(tr, "td", "");
    add(topicCell, "strong", t.topic);
    add(topicCell, "small", t.priority_reason);
    const details = add(topicCell, "details", ""), summary = add(details, "summary", "View paper evidence");
    const list = add(details, "ul", "");
    (t.paper_evidence || []).forEach(paper => {
      const year = paper.year ? String(paper.year) : "year unknown";
      const refText = (paper.question_refs || []).map(ref => [ref.question_number ? `Q${ref.question_number}` : "", ref.page ? `page ${ref.page}` : ""].filter(Boolean).join(", ")).filter(Boolean).join("; ");
      add(list, "li", `${paper.paper} · ${year} · ${paper.question_appearances} question(s) · ${paper.marks} marks${refText ? ` · ${refText}` : ""}`);
    });
    if (!t.paper_evidence || !t.paper_evidence.length) add(list, "li", "No source paper could be confirmed.");
    add(tr, "td", `${t.distinct_papers} of ${t.total_papers}`);
    add(tr, "td", t.question_appearances);
    add(tr, "td", t.marks);
    add(tr, "td", t.years.length ? t.years.join(", ") : "Unknown");
    const priority = add(tr, "td", t.priority); priority.className = "priority-tag";
  });
  predicted = d.important_questions.map(q => q.question);
  d.important_questions.forEach((q, i) => { add($("questions"), "h3", (i+1) + ". " + q.question + " (" + q.marks + " marks)"); add($("questions"), "div", q.answer); add($("questions"), "small", "Source: " + q.source); });
  d.revision.forEach(s => { add($("revision"), "h3", s.heading); const ul = add($("revision"), "ul", ""); s.points.forEach(p => add(ul, "li", p)); add($("revision"), "small", "Source: " + s.source); });
  d.warnings.forEach(w => add($("warnings"), "div", w).className = "note");
  $("sampletag").hidden = !d.sample; $("tester").hidden = d.sample;
  $("result").hidden = false; renderPlan(d.topics); $("result").scrollIntoView({behavior:"smooth", block:"start"});
}
$("sample").onclick = async () => {
  $("sample").disabled = true;
  try { show(await api("/api/sample")); }
  catch(e) { say("msg", e.message, true); }
  finally { $("sample").disabled = false; }
};

$("form").onsubmit = async ev => {
  ev.preventDefault();
  if (!$("exam-context-wrap").hidden && !$("exam-context").value.trim()) return say("msg", `Add ${$("exam-context-label").textContent.toLowerCase()} first.`, true);
  if (!$("key").value.trim()) return say("msg", "Add your Gemini API key in step 1.", true);
  const size = [...$("form").querySelectorAll("input[type=file]")].flatMap(i => [...i.files]).reduce((a, f) => a + f.size, 0);
  if (size > 4 * 1024 * 1024) return say("msg", "Files are over 4 MB. Use fewer or smaller PDFs.", true);
  saveKey(); store.set("pk_exam_date", $("exam-date").value); store.set("pk_daily_minutes", $("daily-minutes").value);
  $("go").disabled = true; $("result").hidden = true; say("msg", "Reading your files. This can take a few minutes. Keep this page open.");
  try { show(await post("/api/analyse", new FormData($("form")))); say("msg", "Done. Your sheet is below."); }
  catch(e) { say("msg", e.message, true); }
  $("go").disabled = false;
};
async function loadExamProfiles(){
  const result = await api("/api/exams");
  const select = $("exam-profile"), saved = store.get("pk_exam_profile") || "general";
  const statusLabels = {
    user_defined: "User-defined context",
    verified_scoring_rules: "Verified 2026 scoring rules",
    verified_structure_no_auto_grading: "Verified structure; no automatic subjective grading",
    source_review_required: "Official source listed; details still need review",
    subject_specific_sources: "Subject-specific official sources",
    region_required: "Choose a province or municipality first",
    course_required: "Choose the Oxford course and test first",
    institution_required: "Choose the university and assessment stage first"
  };
  result.profiles.filter(profile => profile.id !== "general").forEach(profile => {
    const option = add(select, "option", `${profile.name} · ${statusLabels[profile.status] || "Research required"}`);
    option.value = profile.id;
  });
  select.value = [...select.options].some(option => option.value === saved) ? saved : "general";
  function showProfile(){
    const profile = result.profiles.find(item => item.id === select.value) || result.profiles[0];
    $("profile-status").textContent = `${statusLabels[profile.status] || "Research required"}. ${profile.guidance}`;
    $("exam-context-wrap").hidden = !profile.context_label;
    $("exam-context-label").textContent = profile.context_label || "Exam context";
    $("exam-context").placeholder = profile.context_label || "";
    $("exam-context").value = store.get(`pk_exam_context_${profile.id}`);
    const links = $("profile-sources"); links.textContent = "";
    profile.sources.forEach(source => {
      try {
        const url = new URL(source.url);
        if (url.protocol !== "https:") return;
        const link = add(links, "a", source.title); link.href = url.href; link.target = "_blank"; link.rel = "noopener noreferrer";
      } catch(e) {}
    });
    const scorable = profile.components.filter(component => component.kind === "objective" && component.correct_marks);
    $("score-tool").hidden = scorable.length === 0;
    $("score-component").textContent = "";
    scorable.forEach(component => {
      const option = add($("score-component"), "option", `${component.name} · ${component.question_count} questions`);
      option.value = component.id;
    });
    $("score-result").textContent = "";
  }
  select.onchange = () => { store.set("pk_exam_profile", select.value); showProfile(); };
  $("exam-context").onchange = () => store.set(`pk_exam_context_${select.value}`, $("exam-context").value.trim());
  showProfile();
}
loadExamProfiles().catch(error => { $("profile-status").textContent = `Exam catalogue unavailable: ${error.message}`; });
$("score-run").onclick = async () => {
  const values = [$("score-correct"), $("score-incorrect"), $("score-unanswered")].map(input => Number(input.value));
  if (values.some(value => !Number.isInteger(value) || value < 0)) {
    $("score-result").textContent = "Enter non-negative whole-number counts.";
    return;
  }
  $("score-run").disabled = true;
  $("score-result").textContent = "Calculating…";
  try {
    const [correct, incorrect, unanswered] = values;
    const result = await api(`/api/exams/${$("exam-profile").value}/score`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({component_id: $("score-component").value, correct, incorrect, unanswered})
    });
    const qualifying = result.qualifying_marks === undefined ? "" : ` · ${result.meets_qualifying_marks ? "meets" : "below"} the ${result.qualifying_marks}-mark qualifying threshold`;
    $("score-result").textContent = `Raw score: ${result.raw_score} / ${result.maximum_from_question_count}${qualifying}. Answer correctness was not checked.`;
  } catch(error) { $("score-result").textContent = error.message; }
  finally { $("score-run").disabled = false; }
};

$("testbtn").onclick = async () => {
  const file = $("hidden").files[0], out = $("score"); out.textContent = "";
  if (!file) { out.textContent = "Choose a paper first."; return; }
  $("testbtn").disabled = true; out.textContent = "Checking...";
  try {
    const d = await post("/api/test", form({hidden: file, questions: JSON.stringify(predicted)}));
    out.textContent = ""; add(out, "h3", d.percent + "% estimated topic coverage (" + d.got + " of " + d.total + " " + d.unit + ")");
    const ul = add(out, "ul", ""); d.matches.forEach(m => add(ul, "li", (m.covered ? "✅ " : "❌ ") + m.question));
    add(out, "small", "The AI judges the matches, so check them yourself.");
  } catch(e) { out.textContent = e.message; }
  $("testbtn").disabled = false;
};
refresh().catch(() => { $("setup").hidden = false; });
