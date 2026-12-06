"use strict";
// Final order 79: "This chat's log". The page reads one chat's log file through GET /staff/api/chat/<id>/log (a staff
// sign-in) and tells each entry in plain words, with the entry as written one click below. Every word comes from
// /log_words.json. Every value from the log is put on the page as text (textContent), never as page code: a customer
// can type anything, and it is in the log.
(() => {
  const $ = (id) => document.getElementById(id);
  let words = null;

  function el(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function fill(template, values) {
    return template.replace(/\{(\w+)\}/g, (whole, key) => (key in values ? String(values[key]) : whole));
  }

  function spaced(action) {
    return String(action === undefined || action === null ? "" : action).replace(/_/g, " ");
  }

  function asObject(value) {
    return value && typeof value === "object" && !Array.isArray(value) ? value : {};
  }

  function present(value) {
    return value !== undefined && value !== null && value !== "";
  }

  // The headline and whether the row is a main step, by the entry's action (and the call, for session_call).
  function headline(entry) {
    if ("unreadable" in entry) return {text: words.page.unreadable, main: true};
    const nv = asObject(entry.new_value);
    const heads = words.headlines;
    let key = entry.action;
    if (key === "session_call") key = heads["session_call " + nv.call] ? "session_call " + nv.call : "session_call";
    const head = Object.prototype.hasOwnProperty.call(heads, key) ? heads[key] : words.other;
    const agent = /released to ([\w-]+)/.exec(String(entry.reason || ""));
    const values = {
      entity_id: present(entry.entity_id) ? entry.entity_id : "",
      language: present(nv.language) ? nv.language : "",
      call: present(nv.call) ? nv.call : "",
      agent: agent ? agent[1] : (present(nv.to) ? nv.to : ""),
      actor: present(entry.actor) ? entry.actor : "",
      verdict: words.verdicts[entry.verdict] || (present(entry.verdict) ? entry.verdict : ""),
      action: spaced(entry.action),
    };
    return {text: fill(head.text, values), main: Boolean(head.main)};
  }

  function proposals(nv) {
    return Array.isArray(nv.proposals) ? nv.proposals.map(asObject) : [];
  }

  // The detail lines, each only when the entry has the field, in the order's order: [label key, [values]].
  function details(entry) {
    const nv = asObject(entry.new_value);
    const out = [];
    let texts = [];
    if (typeof nv.text === "string" && nv.text) texts = [nv.text];
    else if (typeof nv.sentence === "string" && nv.sentence) texts = [nv.sentence];
    else if (entry.action === "propose") {
      texts = proposals(nv).map((p) => asObject(p.args).message).filter((m) => typeof m === "string" && m);
    }
    if (texts.length) out.push(["text", texts]);
    if (entry.action === "gate") {
      const why = (Array.isArray(nv.reasons) ? nv.reasons : []).map((r) => asObject(r).text).filter(present);
      if (why.length) out.push(["why", why]);
    } else if (present(entry.reason)) {
      out.push(["why", [entry.reason]]);
    }
    if (Array.isArray(entry.clause_ids) && entry.clause_ids.length) out.push(["clauses", [entry.clause_ids.join(", ")]]);
    if (entry.action === "propose") {
      const acts = proposals(nv).map((p) => [p.verb, p.target].filter(present).join(" ")).filter(Boolean);
      if (acts.length) out.push(["act", acts]);
    }
    const ms = entry.action === "propose" ? entry.model_ms : entry.action === "gate" ? entry.gate_ms : null;
    if (typeof ms === "number") out.push(["took", [fill(words.labels.ms, {n: Math.round(ms)})]]);
    return out;
  }

  function row(entry, line, brokenAt) {
    const head = headline(entry);
    const item = el("li", "log-row" + (head.main ? " main" : ""));
    const seq = present(entry.seq) ? entry.seq : line;
    item.dataset.seq = String(seq);
    if (entry.action === "gate" && words.verdicts[entry.verdict]) item.classList.add("verdict-" + entry.verdict);
    if (brokenAt === line) item.classList.add("broken");
    const top = el("p", "row-top");
    top.append(el("span", "seq", "#" + seq), " ", el("span", "ts", present(entry.ts) ? entry.ts : ""), " ");
    const who = el("span", "actor", present(entry.actor) ? entry.actor : "");
    who.dir = "auto";
    top.append(who);
    item.append(top, el("p", "headline", head.text));
    details(entry).forEach(([key, values]) => {
      const box = el("div", "detail");
      box.append(el("span", "label", words.labels[key]));
      values.forEach((value) => {
        const said = el("p", "value", value);
        said.dir = "auto";
        box.append(said);
      });
      item.append(box);
    });
    const fold = el("details", "as-written");
    const pre = el("pre", "", "unreadable" in entry ? entry.unreadable : JSON.stringify(entry, null, 2));
    pre.dir = "ltr";
    fold.append(el("summary", "", words.page.as_written), pre);
    item.append(fold);
    return item;
  }

  function show(view) {
    $("log-rows").classList.toggle("main-only", view === "main");
    $("view-main").setAttribute("aria-pressed", String(view === "main"));
    $("view-all").setAttribute("aria-pressed", String(view === "all"));
  }

  function notice(key) {
    const box = $("log-notice");
    box.replaceChildren(el("span", "", words.page[key]));
    if (key === "not_signed_in") {
      const a = el("a", "", words.page.staff_link);
      a.href = "/staff";
      box.append(" ", a);
    }
  }

  function draw(data, wantedCase) {
    const p = words.page;
    $("log-file").textContent = fill(p.file_line, {name: data.file, n: data.count});
    $("log-file").hidden = false;
    const chain = $("log-chain");
    chain.textContent = data.chain_ok ? p.chain_ok : fill(p.chain_broken, {n: data.broken_at});
    chain.classList.toggle("chain-broken", !data.chain_ok);
    chain.classList.toggle("chain-ok", Boolean(data.chain_ok));
    chain.hidden = false;
    $("view-main").textContent = p.main_steps;
    $("view-all").textContent = fill(p.all_entries, {n: data.count});
    $("log-views").hidden = false;
    $("log-rows").replaceChildren(...data.entries.map((entry, i) => row(entry, i + 1, data.broken_at)));
    if (wantedCase) {
      const target = [...$("log-rows").children].find((li, i) => {
        const e = data.entries[i];
        return e.action === "case_opened" && e.entity_id === wantedCase;
      });
      if (target) {
        target.classList.add("marked");
        target.scrollIntoView({block: "center"});
      }
    }
  }

  async function init() {
    const r = await fetch("/log_words.json", {credentials: "same-origin"});
    words = await r.json();
    document.title = words.page.title;
    $("log-title").textContent = words.page.title;
    $("log-intro").textContent = words.page.intro;
    $("view-main").addEventListener("click", () => show("main"));
    $("view-all").addEventListener("click", () => show("all"));
    const wanted = new URLSearchParams(location.hash.replace(/^#/, ""));
    const chat = wanted.get("chat");
    if (!chat || !/^[0-9a-f]{32}$/.test(chat)) return notice("no_chat");
    $("log-notice").textContent = words.page.loading;
    let answer;
    try {
      answer = await fetch("/staff/api/chat/" + encodeURIComponent(chat) + "/log", {credentials: "same-origin"});
    } catch (e) {
      return notice("error");
    }
    if (answer.status === 401) return notice("not_signed_in");
    if (answer.status === 404) return notice("not_found");
    if (answer.status !== 200) return notice("error");
    $("log-notice").replaceChildren();
    draw(await answer.json(), wanted.get("case"));
  }

  document.addEventListener("DOMContentLoaded", init);
})();
