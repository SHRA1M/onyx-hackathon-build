"use strict";
// Final order 25a: the staff page. The name the gate gets is the server's sign-in record, never a field sent here.
(() => {
  const $ = (id) => document.getElementById(id);
  const el = Onyx.el;
  let chatId = null;
  let casesKey = "";
  let shown = -1;
  let timer = null;
  let asking = false;  // final order 73: an adviser ask is awaited
  const CASES_PERIOD = 1500;  // final order 40c: the case list's refresh, the adviser desk's too

  function dl(rows) {
    const list = el("dl", "fields");
    rows.forEach(([label, value]) => {
      list.append(el("dt", "", Onyx.T(label)));
      const dd = el("dd");
      if (value instanceof Node) dd.append(value);
      else dd.textContent = value;
      dd.dir = "auto";
      list.append(dd);
    });
    return list;
  }

  function reasonForm(name, caseId) {
    const form = el("form", "decide");
    const label = el("label", "", Onyx.T("reason_label"));
    const input = el("input");
    input.required = true;
    label.append(" ", input);
    form.append(label, el("button", name === "refuse" ? "plain" : "", Onyx.T(name)));  // 25b-2: refuse is plain
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!input.value.trim()) {
        Onyx.notice($("notice"), {notice: "reason_needed"});
        return;
      }
      await outcome(await Onyx.call("POST", "/staff/api/chat/" + chatId + "/" + name,
                                    {case: caseId, reason: input.value}));
    });
    return form;
  }

  // Final order 46: a person on shift closes a hand-over or complaint case, with a closing note (1 to 300 characters).
  function closeForm(caseId) {
    const form = el("form", "close-form");
    const label = el("label", "", Onyx.T("close_note_label"));
    const input = el("input");
    input.required = true;
    input.maxLength = 300;
    label.append(" ", input);
    form.append(label, el("button", "", Onyx.T("close_case")));
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const note = input.value.trim();
      if (!note || note.length > 300) {
        Onyx.notice($("notice"), {notice: "note_needed"});
        return;
      }
      await outcome(await Onyx.call("POST", "/staff/api/chat/" + chatId + "/close", {case: caseId, note: note}));
    });
    return form;
  }

  // Final order 63: the case's running number across all chats, from the server ("Case 2"). Display only.
  function caseNumber(c) {
    return Onyx.T("case_number").replace("{n}", String(c.number));
  }

  function closedLine(c) {  // every value as text, never as page code
    const time = new Date(c.time).toISOString().slice(0, 16).replace("T", " ");
    const values = {n: String(c.number), kind: c.kind, person: c.person, time: time, note: c.note};  // order 63
    const line = Onyx.T("closed_case_line").replace(/\{(n|kind|person|time|note)\}/g, (_, k) => values[k]);
    const item = el("li", "", line);
    item.dir = "auto";
    return item;
  }

  // Final order 48: the closed cases as a button that carries their number. One case: its line shows. Two or more:
  // folded until a click. A click opens or folds; that choice is kept across the page's refresh and dropped when
  // another chat is opened (closedOpen null means "not clicked": open for one case, folded for more).
  let closedOpen = null;
  let closedChat = null;

  function renderClosed(list) {
    const box = $("closed-cases");
    if (closedChat !== chatId) {
      closedChat = chatId;
      closedOpen = null;
    }
    if (!list || !list.length) return box.replaceChildren();
    const items = el("ul", "closed");
    items.id = "closed-list";
    list.forEach((c) => items.append(closedLine(c)));
    const button = el("button", "plain", Onyx.T("closed_cases_count").replace("{n}", String(list.length)));
    button.type = "button";
    button.setAttribute("aria-controls", items.id);
    const show = () => {
      items.hidden = !(closedOpen === null ? list.length === 1 : closedOpen);
      button.setAttribute("aria-expanded", String(!items.hidden));
    };
    button.addEventListener("click", () => {
      closedOpen = items.hidden;
      show();
    });
    show();
    box.replaceChildren(button, items);
  }

  // Final order 61: the one plain line that says why a case is there, from its kind and act by fixed page text (no
  // model writes it). An act with no plain words shows as its own name.
  function plainAct(verb) {
    return Onyx.has("case_act_" + verb) ? Onyx.T("case_act_" + verb) : verb;
  }

  function plainLine(c) {
    if (c.kind === "handover") return Onyx.T("case_why_handover");
    if (c.kind === "complaint") return Onyx.T("case_why_complaint");
    if (c.kind === "hold" && c.verb === "propose_sale") return Onyx.T("case_why_hold_sale");
    const key = c.kind === "hold" ? "case_why_hold" : c.kind === "block" ? "case_why_block" : null;
    return key ? Onyx.T(key).replace("{act}", plainAct(c.verb)) : c.kind + ", " + c.verb;
  }

  // Final order 61: a clause id as a link to its document, when the server sent a source for it (the id passed the
  // clause check: scripts/check_clause_sources_61.py). The address is the manifest's, with #page=N for a PDF page.
  // No source: the id as plain text, as before.
  function clauseId(id, sources) {
    const source = sources && sources[id];
    if (!source || !/^https:\/\//.test(source.url)) return document.createTextNode(id);
    const a = el("a", "clause-link", id);
    a.href = source.url + (source.page ? "#page=" + source.page : "");
    a.title = source.title;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    return a;
  }

  function caseBlock(c) {
    const box = el("article", "case verdict-" + c.verdict);  // 25b-2: the verdict colour
    box.append(el("h3", "", caseNumber(c)));  // final order 63: the staff number; requests below keep c.id
    // Final order 61: first why the case is here, then the law behind it (each clause a link to its source), then the
    // fields as before, then the code's own reasons, word for word, in a fold that starts closed.
    const why = el("div", "case-why");
    why.append(el("h4", "", Onyx.T("case_why_heading")), el("p", "", plainLine(c)));
    const clauses = el("ul", "case-law");
    c.clause_ids.forEach((id) => {
      const li = el("li");
      li.append(clauseId(id, c.sources));
      if (c.quotes[id]) li.append(": " + c.quotes[id]);
      li.dir = "auto";
      clauses.append(li);
    });
    const law = el("div", "case-law-box");
    law.append(el("h4", "", Onyx.T("case_law_heading")), clauses);
    const reasons = el("ul");
    c.reasons.forEach((r) => { const li = el("li", "", r); li.dir = "auto"; reasons.append(li); });
    const fold = el("details", "code-reasons");
    // Final order 63: the fold's first line names the case's id in the chat's log, so "Case 2" traces to its record.
    // Final order 79: that sentence is a link to the chat's log page, on that case's row.
    const logId = el("a", "", Onyx.T("case_log_id").replace("{id}", c.id));
    logId.href = logAddress(chatId) + "&case=" + encodeURIComponent(c.id);
    logId.target = "_blank";
    logId.rel = "noopener";
    const logLine = el("p", "case-log-id");
    logLine.append(logId);
    fold.append(el("summary", "", Onyx.T("case_code_reasons")), logLine, reasons);
    box.append(why, law, dl([["field_kind", c.kind], ["field_act", c.verb + " " + c.target],
                             ["field_verdict", c.verdict], ["field_proposal_quote", c.proposal_quote || ""]]), fold);
    // Final order 25b-1, C.1: a button only when the server's field is true; otherwise the matching line.
    if (c.can_release) box.append(reasonForm("release", c.id));
    if (c.can_refuse) box.append(reasonForm("refuse", c.id));
    if (!c.can_release) box.append(el("p", "", Onyx.T(noDecisionLine(c))));
    if (c.can_close) box.append(closeForm(c.id));  // final order 46
    else if (c.can_close === false && (c.kind === "handover" || c.kind === "complaint")) {
      box.append(el("p", "", Onyx.T("close_reply_first")));
    }
    return box;
  }

  function noDecisionLine(c) {
    if (c.kind === "handover" || c.kind === "complaint") return "no_decision_handover";
    if (c.kind === "block" || c.verdict === "block") return "no_release_block";
    return "no_release_customer_step";
  }

  function renderChat(view) {
    const key = JSON.stringify([view.cases, view.closed_cases || []]);
    if (key !== casesKey) {
      casesKey = key;
      $("case-details").replaceChildren(...view.cases.map(caseBlock));
      renderClosed(view.closed_cases);  // final order 46
    }
    if (view.lines.length !== shown) {
      $("staff-lines").replaceChildren(...view.lines.map((entry, i) => Onyx.line(entry, (view.names || {})[i])));  // 38b
      shown = view.lines.length;
    }
  }

  // Final order 57: the bold line that leads a case tile: the customer's name from the account card's key (as the
  // customer page reads it), the account and the chat's language. No name key for the account: the name is left out.
  function whoLine(c) {
    const key = "card_" + String(c.subscriber).toLowerCase() + "_name";
    const parts = [Onyx.T("card_account") + " " + c.subscriber, Onyx.T(c.lang === "ar" ? "case_lang_ar" : "lang_en")];
    if (Onyx.has(key)) parts.unshift(Onyx.T(key));
    return parts.join(" · ");
  }

  // Final order 40c: the one drawing of a case row, used by this page and the adviser desk; `onOpen` is what "Open" does.
  // Final order 57: a tile, led by the bold line. Final order 61: under it the plain line, then the case number in
  // small grey (the row carries no time), then "Open". The old code line is gone from the tile.
  function caseRow(c, onOpen) {
    const item = el("li");
    item.append(el("strong", "case-who", whoLine(c)), el("span", "case-why-line", plainLine(c)),
                el("span", "case-number", caseNumber(c)));
    const open = el("button", "plain", Onyx.T("open_case"));  // final order 25b-2: class names only
    open.type = "button";
    open.addEventListener("click", () => onOpen(c));
    item.append(open);
    return item;
  }

  function renderCases(data) {
    $("no-cases").hidden = data.cases.length > 0;
    $("cases").replaceChildren(...data.cases.map((c) => caseRow(c, () => select(c.chat))));
  }

  // Final order 40c: /staff#chat=<id> (from the adviser desk's "Open") opens that chat once, after the sign-in check,
  // when the id is among the chats GET /staff/api/cases lists; otherwise nothing opens and a plain notice says so.
  // The fragment is then taken off the address, so a refresh does not reopen it.
  let wanted = null;

  function chatFromAddress() {
    const m = /^#chat=(.+)$/.exec(location.hash);
    return m ? decodeURIComponent(m[1]) : null;
  }

  function openFromAddress(data) {
    const id = wanted;
    wanted = null;
    history.replaceState(null, "", location.pathname + location.search);
    if ((data.chats || []).includes(id)) return select(id);
    Onyx.notice($("notice"), {notice: "desk_chat_gone"});
  }

  // Final order 79: the log page of one chat, read from its file (a staff sign-in), opened in a new tab.
  function logAddress(id) {
    return "/log#chat=" + encodeURIComponent(id);
  }

  async function select(id) {
    chatId = id;
    $("chat-log-link").href = logAddress(id);
    casesKey = "";
    shown = -1;
    $("adviser-answer").replaceChildren();
    $("case-view").hidden = false;
    await poll();
  }

  async function poll() {
    const r = await Onyx.call("GET", "/staff/api/cases");
    if (r.status === 401) return signedOut();
    if (r.status === 200) renderCases(r.data);
    if (r.status === 200 && wanted) return openFromAddress(r.data);
    if (chatId) {
      const v = await Onyx.call("GET", "/staff/api/chat/" + chatId);
      if (v.status === 200) renderChat(v.data);
    }
  }

  async function outcome(r) {
    if (r.status === 200 && r.data.refused) {
      $("notice").replaceChildren(el("span", "", Onyx.T("gate_refused") + " "), el("span", "", r.data.refused));
    } else if (r.status === 200 && !r.data.notice) {
      $("notice").textContent = Onyx.T("done");
    } else {
      Onyx.notice($("notice"), r.data);
    }
    await poll();
  }

  // Final order 73: while an adviser ask is awaited, the box and Ask are disabled and the desk's own waiting sign shows
  // (adviser.js setBusy), so a second Enter or click sends nothing.
  function setAsking(busy) {
    asking = busy;
    $("adviser-text").disabled = busy;
    $("adviser-send").disabled = busy;
    $("adviser-busy").hidden = !busy;
  }

  // Final order 40: the one drawing of an adviser answer, into the box given; the adviser desk page draws with it too.
  function drawAdviser(box, data) {
    box.replaceChildren();
    if (data.notice) return Onyx.notice(box, data);
    const a = data.adviser;
    if (a.answer) {
      box.append(el("p", "", Onyx.T("adviser_abstained")));
      const list = el("ul");
      a.searched.forEach((s) => { const li = el("li", "", s.label + ": " + s.says); li.dir = "auto"; list.append(li); });
      box.append(list);
      return;
    }
    // Final order 25b-1, D.2: nothing returned is said plainly, never an empty box.
    if (!a.proposals || a.proposals.length === 0 || a.held_for_a_person) {
      box.append(el("p", "", Onyx.T("adviser_nothing")));
      return;
    }
    box.append(el("p", "", Onyx.T("adviser_answer")));
    // D.3: per proposal, the code's verdict line, the adviser's sentence, the clauses and quoted words, what the code
    // found (hold or block), then the adviser's own reasoning, each in its own row.
    a.proposals.forEach((p) => {
      if (p.verb === "flag_gap") return;  // final order 36: a flagged gap is shown as a gap line below, not as an answer
      const part = el("div", "adviser-answer");
      part.append(el("p", "verdict-line verdict-" + p.verdict, Onyx.T("adviser_verdict_" + p.verdict)));
      const ids = el("span");  // final order 61: each clause id a link to its source, when it has one
      (Array.isArray(p.clause_ids) ? p.clause_ids : []).forEach((id, i) => {
        if (i) ids.append(", ");
        ids.append(clauseId(id, p.sources));
      });
      const rows = [["adviser_says", p.message || ""], ["field_clauses", ids],
                    ["field_proposal_quote", p.quote || ""]];
      if (p.verdict === "hold" || p.verdict === "block") {
        const found = el("ul");
        (p.reasons || []).forEach((r) => { const li = el("li", "", r); li.dir = "auto"; found.append(li); });
        rows.push(["adviser_code_reasons", found]);
      }
      rows.push(["adviser_reasoning", p.rationale || ""]);
      part.append(dl(rows));
      box.append(part);
    });
    // Final order 36: the gaps the adviser also flagged, one plain line each (id and its line from gaps.json), under
    // the answer. The label follows the chat's language (Iyas, 2026-11-29, option a); the rest of the page stays English.
    if (a.gaps_beside && a.gaps_beside.length) {
      const side = el("div", "gap-beside");
      const label = el("p", "", Onyx.TL("adviser_gap_beside", a.gaps_lang));
      label.dir = a.gaps_lang === "ar" ? "rtl" : "ltr";
      label.lang = a.gaps_lang === "ar" ? "ar" : "en";
      side.append(label);
      const list = el("ul");
      a.gaps_beside.forEach((g) => { list.append(el("li", "", g.id + (g.line ? ": " + g.line : ""))); });
      side.append(list);
      box.append(side);
    }
  }

  function signedOut() {
    if (timer) clearInterval(timer);
    timer = null;
    $("desk").hidden = true;
    $("who").hidden = true;
    $("sign-in-form").hidden = false;
  }

  function signedIn(name) {
    $("who-name").textContent = name;
    $("who").hidden = false;
    $("sign-in-form").hidden = true;
    $("desk").hidden = false;
    poll();
    if (!timer) timer = setInterval(poll, CASES_PERIOD);
  }

  async function init() {
    await Onyx.loadText();
    document.title = Onyx.T("staff_title");
    // Final order 73: the Adviser desk's waiting sign (adviser.html #busy), drawn the same way above the adviser box; it
    // sits inside the form so the wide layout's grid (page.css) needs no new area.
    const sign = el("p", "busy");
    sign.id = "adviser-busy";
    sign.dataset.text = "busy";
    sign.textContent = Onyx.T("busy");
    sign.hidden = true;
    $("adviser-form").prepend(sign);
    wanted = chatFromAddress();
    const roster = await Onyx.call("GET", "/api/roster");
    (roster.data.names || []).forEach((name) => {
      const option = el("option", "", name);
      option.value = name;
      $("name").append(option);
    });
    $("sign-in-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const r = await Onyx.call("POST", "/staff/api/sign_in", {name: $("name").value, passcode: $("passcode").value});
      $("passcode").value = "";
      if (r.status === 200) {
        $("notice").replaceChildren();
        signedIn(r.data.name);
      } else {
        Onyx.notice($("notice"), r.data);
      }
    });
    $("sign-out").addEventListener("click", async () => {
      await Onyx.call("POST", "/staff/api/sign_out", {});
      signedOut();
    });
    // Final order 57: "All cases" hides the case view and shows the full grid. It sends nothing; the case stays open on
    // the server, and opening a tile shows it again.
    $("all-cases").addEventListener("click", () => {
      chatId = null;
      $("case-view").hidden = true;
    });
    $("reply-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const text = $("reply-text").value;
      if (!text.trim() || !chatId) return;
      $("reply-text").value = "";
      await outcome(await Onyx.call("POST", "/staff/api/chat/" + chatId + "/reply", {text: text}));
    });
    // Final order 73: one ask at a time. The box empties at once and waits disabled; on a failure or a refusal the
    // question goes back in the box.
    $("adviser-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      if (asking) return;
      const text = $("adviser-text").value;
      if (!text.trim() || !chatId) return;
      $("adviser-text").value = "";
      setAsking(true);
      let r = {status: 0, data: {notice: "error"}};
      try {
        r = await Onyx.call("POST", "/staff/api/chat/" + chatId + "/ask_adviser", {text: text});
        drawAdviser($("adviser-answer"), r.data);
      } finally {
        setAsking(false);
        if (r.status !== 200) $("adviser-text").value = text;
      }
    });
    // Final order 38b, point 5: Enter alone sends, through each form's own submit, as its button does; Shift and Enter
    // is a new line. The same key checks as the customer page (final order 34): nothing while a word is being composed,
    // nothing while the box is empty or its button is disabled or hidden.
    [["reply-text", "reply-form", "reply-send"], ["adviser-text", "adviser-form", "adviser-send"]].forEach(([box, form, send]) => {
      $(box).addEventListener("keydown", (event) => {
        if (event.key !== "Enter" || event.shiftKey || event.ctrlKey || event.altKey || event.metaKey) return;
        if (event.isComposing || event.keyCode === 229) return;
        event.preventDefault();
        if (!$(box).value.trim() || $(send).disabled || $(send).hidden) return;
        $(form).requestSubmit($(send));
      });
    });
    const me = await Onyx.call("GET", "/staff/api/me");
    if (me.status === 200) signedIn(me.data.name);
    else signedOut();
  }

  Onyx.drawAdviser = drawAdviser;  // final order 40: shared with the adviser desk, not written twice
  Onyx.caseRow = caseRow;  // final order 40c: the case row, shared the same way
  Onyx.logAddress = logAddress;  // final order 79: the adviser desk links its own chat's log the same way
  Onyx.casesPeriod = CASES_PERIOD;
  document.addEventListener("DOMContentLoaded", () => { if ($("case-view")) init(); });  // the staff page only
})();
