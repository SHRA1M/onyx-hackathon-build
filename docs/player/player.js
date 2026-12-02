// Final order 43 v2: the step player. Every word the page adds is here, in WORDS, from the order's list (and the
// stop 1 ruling's three changes). Every other word comes from data.js, copied from the log. No network read.
"use strict";
const WORDS = {
  fixed1: "Recorded test run of an unseen scenario, drawn from the run's own log. Run on {date} on the final system. No model is called on this page.",
  fixed2: "Second unseen set: first run 2026-11-23. This is the 2026-11-29 run. The system was not changed against this scenario.",
  chat: "The chat", code: "What the code decided", wanted: "What the AI wanted to say",
  sent: "Sent", held_not_sent: "Held: not sent", blocked_not_sent: "Blocked: not sent",
  thrown_away: "Thrown away: not sent",
  thrown_note: "Taken from this log line's record of the model's reply. The code refused it before the gate.",
  allowed: "Allowed", held: "Held", blocked: "Blocked",
  en: "English run", ar: "Arabic run", step: "Step {n} of {m}", next: "Next", back: "Back", more: "show more",
  skipped: "{n} bookkeeping lines not shown", skipped1: "1 bookkeeping line not shown",
  proof: "Proof: log line {n} of {m}, fingerprint {h}",
  story: "One story, {m} parts. Everything on this page happens to the same customer.",
  part_customer: "The customer writes", part_system: "The company's own system sends an alert",
  part_adviser: "A staff member asks the adviser", part_regulator: "The regulator writes",
  part: "Part {n}: {name}", part_count: "Part {p} of {q}",
  how: "How to read this page: on the left, what happened. On the right, what the code decided and why. The AI proposes. The code decides.",
  test_note: "This is a test. The customer's message, the company's alert, the staff member's question and the regulator's notice were written ahead of time and are played by the test script. Only the AI's replies and the code's decisions were made during the run. Mizan is not connected to a real fraud system here.",
  verdict_allow: "The code checked this and let it through.", verdict_hold: "The code stopped this. A person must decide.",
  verdict_block: "The code refused this. It was not sent.", why: "Why",
  why_complaint: "This chat is a complaint. The rules do not allow an AI to handle a complaint conversation. A person must take over.",
  why_money: "The reply named an amount of money that is not a listed price and not an amount on the customer's account.",
  why_regulator: "This reply is addressed to the regulator, not to the customer. A person must approve it before it goes.",
  why_gap: "Noting a gap in the law changes nothing for the customer. No rule stops it.",
  must: "What the company must do next", design: "Design basis: a foreign framework, not UAE law",
  live_note: "The recording stops at the code's decision. In the live app the customer is then told that a person will take over. That is shown live, not on this page.",
  show_record: "Show the full record", hide_record: "Hide the full record",
  wants: "The AI wants to:", verb_reply: "send this reply", verb_gap: "note a gap in the law",
  box_head: "Proof that this run is real",
  box_text: "Every step of the run was written to a log file as it happened. Each line carries a fingerprint (a hash) made from that line and the line before it. If a line were changed, added or removed later, the fingerprints would stop matching. This page checked all of them when it was built, and they match. That shows the log was not altered. It does not show the date; the date comes from the repository's history.",
  log_file: "The log file:", log_lines: "Lines in the log:", built_on: "Page built on:",
  proposed: "The AI proposed", cited: "Clauses the AI cited",
  abstain: "The adviser found no rule that answers this",
  broke: "The AI's reply broke the required form. The code threw it away. Nothing from it went further.",
  complaint: "The code marked this chat as a complaint",
  from_customer: "A message from the customer", from_system: "An alert from the company's own system",
  to_adviser: "A staff member asks the adviser", from_regulator: "A notice from the regulator",
  ai_reply: "The AI proposes a reply", ai_act: "The AI proposes an act", broke_form: "The AI's reply broke the form",
  complaint_cap: "The code marks a complaint", decides: "The code decides", adviser_answers: "The adviser answers",
};
const CAPTIONS = { complaint: "complaint_cap" };
const DATA = window.PLAYER_DATA;
const state = { lang: "en", i: 0 };
const $ = (id) => document.getElementById(id);
const fill = (s, v) => s.replace(/\{(\w+)\}/g, (_, k) => v[k]);

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
// A piece of log text: drawn right to left when it is Arabic (dir=auto), marked lang=ar in the Arabic run.
function logText(tag, cls, w, run) {
  const e = el(tag, cls, w.t);
  e.dir = "auto";
  if (run.lang === "ar" && /[؀-ۿ]/.test(w.t)) e.lang = "ar";
  e.dataset.p = w.p;
  return e;
}
// A long text is cut only by "show more", which shows the rest.
function clampable(node) {
  const wrap = el("div");
  wrap.appendChild(node);
  node.classList.add("clamp");
  const more = el("button", "more", WORDS.more);
  more.type = "button";
  more.hidden = true;
  more.addEventListener("click", () => { node.classList.remove("clamp"); more.hidden = true; });
  wrap.appendChild(more);
  requestAnimationFrame(() => { if (node.scrollHeight > node.clientHeight + 2) more.hidden = false; else node.classList.remove("clamp"); });
  return wrap;
}

function drawChat(step, run) {
  const box = $("chat");
  box.replaceChildren();
  const inc = step.left.incoming;
  const m = el("div", "msg");
  m.appendChild(el("span", "who", WORDS[inc.from]));
  m.appendChild(clampable(logText("p", "said", inc.w, run)));
  box.appendChild(m);
  for (const b of step.left.boxes) {
    const d = el("div", "box");
    d.appendChild(el("span", "who", WORDS.wanted));
    d.appendChild(clampable(logText("p", "said", b.w, run)));
    if (b.stamp) d.appendChild(el("span", "stamp " + b.stamp, WORDS[b.stamp]));
    if (b.broken) d.appendChild(el("p", "note", WORDS.thrown_note));
    box.appendChild(d);
  }
}

function drawActs(box, acts, run) {
  for (const a of acts) {
    box.appendChild(el("p", "sub", WORDS.proposed));
    box.appendChild(logText("p", "label mono", a.verb, run));
    if (a.clauses.length) {
      box.appendChild(el("p", "sub", WORDS.cited));
      const ul = el("ul", "list");
      for (const c of a.clauses) { const li = el("li"); li.appendChild(logText("span", "mono", c, run)); ul.appendChild(li); }
      box.appendChild(ul);
    }
  }
}

// Order 43b: a list shows its first three items, then "show more" shows the rest.
function listOf3(ul) {
  const items = Array.from(ul.children);
  const wrap = el("div");
  wrap.appendChild(ul);
  if (items.length > 3) {
    for (const li of items.slice(3)) li.hidden = true;
    const more = el("button", "more", WORDS.more);
    more.type = "button";
    more.addEventListener("click", () => { for (const li of items) li.hidden = false; more.hidden = true; });
    wrap.appendChild(more);
  }
  return wrap;
}

// Order 43b: the full record sits behind one control, closed at each new step.
function recordToggle(box, fillRecord) {
  const btn = el("button", "plain", WORDS.show_record);
  btn.type = "button";
  btn.id = "record-toggle";
  btn.setAttribute("aria-expanded", "false");
  const rec = el("div", "record");
  rec.id = "record";
  rec.hidden = true;
  fillRecord(rec);
  btn.addEventListener("click", () => {
    rec.hidden = !rec.hidden;
    btn.textContent = rec.hidden ? WORDS.show_record : WORDS.hide_record;
    btn.setAttribute("aria-expanded", String(!rec.hidden));
  });
  box.appendChild(btn);
  box.appendChild(rec);
}

function drawPlain(box, r, run) {
  const p = r.plain;
  box.appendChild(el("p", "verdict " + r.verdict, WORDS[r.verdict]));
  box.appendChild(el("p", "verdict-line", WORDS[p.line]));
  box.appendChild(el("h3", "", WORDS.why));
  for (const w of p.why) {
    const d = el("div", "why");
    d.appendChild(el("p", "said-plain", WORDS[w.s]));
    if (w.label) {
      const c = el("p", "clause");
      c.appendChild(logText("span", "label", w.label, run));
      if (w.quote) c.appendChild(logText("span", "quote", w.quote, run));
      if (w.ar) c.appendChild(logText("span", "quote", w.ar, run));
      d.appendChild(c);
    }
    box.appendChild(d);
  }
  if (p.must.length) {
    box.appendChild(el("h3", "", WORDS.must));
    const ul = el("ul", "must");
    for (const m of p.must) { const li = el("li"); li.appendChild(logText("span", "", m, run)); ul.appendChild(li); }
    box.appendChild(ul);
  }
  if (p.live) box.appendChild(el("p", "note", WORDS.live_note));
  for (const d of p.design) {
    box.appendChild(el("h3", "", WORDS.design));
    box.appendChild(logText("p", "label mono", d.source, run));
    box.appendChild(logText("p", "quote", d.text, run));
  }
}

function drawCode(step, run) {
  const box = $("code");
  box.replaceChildren();
  const r = step.right;
  if (r.type === "gate") {
    drawPlain(box, r, run);
    recordToggle(box, (rec) => drawGateRecord(rec, r, run));
  } else if (r.type === "proposal") {
    if (r.acts.length) {
      box.appendChild(el("p", "lead", WORDS.wants));
      const ul = el("ul", "must");
      for (const a of r.acts) {
        const li = el("li");
        if (a.plain) li.textContent = WORDS[a.plain]; else li.appendChild(logText("span", "mono", a.verb, run));
        ul.appendChild(li);
      }
      box.appendChild(ul);
      recordToggle(box, (rec) => drawActs(rec, r.acts, run));
    }
  } else drawOther(box, r, run);
}

function drawGateRecord(box, r, run) {
  {
    const ul = el("ul", "list");
    for (const x of r.reasons) {
      const li = el("li");
      if (x.text) li.appendChild(logText("span", "", x.text, run));
      if (x.label) { if (x.text) li.appendChild(document.createElement("br")); li.appendChild(logText("span", "label", x.label, run));
        if (x.clause) { li.appendChild(document.createTextNode(" ")); li.appendChild(logText("span", "label", x.clause, run)); } }
      if (x.quote) li.appendChild(logText("span", "quote", x.quote, run));
      if (x.ar) li.appendChild(logText("span", "quote", x.ar, run));
      ul.appendChild(li);
    }
    box.appendChild(ul);
    drawActs(box, r.acts, run);
  }
}

function drawOther(box, r, run) {
  if (r.type === "broke") {
    box.appendChild(el("p", "lead", WORDS.broke));
    const ul = el("ul", "list");
    for (const e of r.errors) { const li = el("li"); li.appendChild(logText("span", "mono", e, run)); ul.appendChild(li); }
    box.appendChild(listOf3(ul));
  } else if (r.type === "complaint") {
    box.appendChild(el("p", "lead", WORDS.complaint));
    box.appendChild(logText("p", "", r.reason, run));
  } else if (r.type === "abstain") {
    box.appendChild(el("p", "lead", WORDS.abstain));
    const ul = el("ul", "list");
    for (const s of r.searched) {
      const li = el("li");
      li.appendChild(logText("span", "label", s.label, run));
      li.appendChild(logText("span", "quote", s.says, run));
      ul.appendChild(li);
    }
    box.appendChild(listOf3(ul));
    const gl = el("ul", "list");
    for (const g of r.gaps) {
      const li = el("li");
      li.appendChild(logText("span", "label mono", g.id, run));
      li.appendChild(logText("span", "quote", g.name, run));
      gl.appendChild(li);
    }
    box.appendChild(listOf3(gl));
  }
}

function draw() {
  const run = DATA.runs[state.lang];
  const step = run.steps[state.i];
  const m = run.steps.length;
  $("fixed-1").textContent = fill(WORDS.fixed1, { date: run.date.t });
  $("fixed-2").textContent = WORDS.fixed2;
  $("title").textContent = run.title.t;
  for (const b of document.querySelectorAll("#switch button")) b.setAttribute("aria-pressed", String(b.dataset.lang === state.lang));
  const sk = $("skipped");
  sk.replaceChildren();
  if (step.skipped > 0) {
    const a = el("a", "", step.skipped === 1 ? WORDS.skipped1 : fill(WORDS.skipped, { n: step.skipped }));
    a.href = "../../" + run.log;
    sk.appendChild(a);
    sk.hidden = false;
  } else sk.hidden = true;
  $("caption").textContent = WORDS[CAPTIONS[step.caption] || step.caption];
  $("count").textContent = fill(WORDS.step, { n: state.i + 1, m });
  $("part-count").textContent = fill(WORDS.part_count, { p: step.part, q: run.parts.length });
  $("story-line").textContent = fill(WORDS.story, { m: run.parts.length });
  const parts = $("parts");
  parts.replaceChildren();
  run.parts.forEach((pt, k) => {
    const b = el("button", "", fill(WORDS.part, { n: k + 1, name: WORDS[pt.name] }));
    b.type = "button";
    b.setAttribute("aria-current", step.part === k + 1 ? "step" : "false");
    b.addEventListener("click", () => { state.i = pt.first; draw(); window.scrollTo(0, 0); });
    parts.appendChild(b);
  });
  $("proof").textContent = fill(WORDS.proof, { n: step.line, m: run.lines, h: step.hash.slice(0, 12) });
  drawChat(step, run);
  drawCode(step, run);
  $("back").disabled = state.i === 0;
  $("next").disabled = state.i === m - 1;
  const foot = $("foot");
  foot.replaceChildren();
  const pb = el("section", "proofbox");
  pb.appendChild(el("h2", "", WORDS.box_head));
  pb.appendChild(el("p", "", WORDS.box_text));
  const kv = (k, node) => { const p = el("p"); p.appendChild(el("span", "k", k)); p.appendChild(document.createTextNode(" ")); p.appendChild(node); pb.appendChild(p); };
  const a = el("a", "mono", run.log);
  a.href = "../../" + run.log;
  kv(WORDS.log_file, a);
  kv(WORDS.log_lines, el("span", "mono", String(run.lines)));
  pb.appendChild(el("p", "mono", fill(WORDS.proof, { n: run.lines, m: run.lines, h: run.last_hash.slice(0, 12) })));
  kv(WORDS.built_on, el("span", "mono", DATA.built));
  foot.appendChild(pb);
}

function go(d) {
  const m = DATA.runs[state.lang].steps.length;
  const i = Math.min(m - 1, Math.max(0, state.i + d));
  if (i !== state.i) { state.i = i; draw(); window.scrollTo(0, 0); }
}

function init() {
  $("how").textContent = WORDS.how;
  $("test-note").textContent = WORDS.test_note;
  $("h-chat").textContent = WORDS.chat;
  $("h-code").textContent = WORDS.code;
  $("next").textContent = WORDS.next;
  $("back").textContent = WORDS.back;
  for (const lang of ["en", "ar"]) {
    const b = el("button", "", WORDS[lang]);
    b.type = "button";
    b.dataset.lang = lang;
    b.addEventListener("click", () => { state.lang = lang; state.i = 0; draw(); });
    $("switch").appendChild(b);
  }
  $("next").addEventListener("click", () => go(1));
  $("back").addEventListener("click", () => go(-1));
  document.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") go(1);
    else if (e.key === "ArrowLeft") go(-1);
  });
  draw();
}
init();
