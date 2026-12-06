"use strict";
// Final order 40: the adviser desk. A signed-in staff member asks the adviser alone, on a customer file they pick. Each
// answer is the staff page's own ask_adviser, through the gate as there, drawn by the staff page's own function
// (Onyx.drawAdviser, staff.js). No customer chat, no case panel. One desk chat is one session; "New chat" starts another.
(() => {
  const $ = (id) => document.getElementById(id);
  const el = Onyx.el;
  let deskId = null;
  let timer = null;

  // Final order 40c: the open customer chats, as the staff page lists them (GET /staff/api/cases, drawn by the staff
  // page's own row, Onyx.caseRow). "Open" goes to the staff page with that chat. The desk shows no customer message.
  function drawChats(data) {
    const chats = new Set(data.cases.map((c) => c.chat)).size;
    $("desk-no-chats").hidden = chats > 0;
    $("desk-chats-count").hidden = chats === 0;
    $("desk-chats-count").textContent = chats === 1 ? Onyx.T("desk_chats_count_one")
      : Onyx.T("desk_chats_count").replace("{n}", chats);
    $("desk-cases").replaceChildren(...data.cases.map((c) => Onyx.caseRow(c, () => {
      location.href = "/staff#chat=" + encodeURIComponent(c.chat);
    })));
  }

  async function refreshChats() {
    const r = await Onyx.call("GET", "/staff/api/cases");
    if (r.status === 401) return signedOut();
    if (r.status === 200) drawChats(r.data);
  }

  function setBusy(busy) {
    $("question").disabled = busy;
    $("ask").disabled = busy;
    $("busy").hidden = !busy;
  }

  function newChat() {
    deskId = null;
    $("desk-log").hidden = true;  // final order 79: a new desk chat has its own log once asked
    $("subscriber").disabled = false;
    $("thread").replaceChildren();
    $("notice").replaceChildren();
  }

  function question(text) {
    const item = el("li", "line from-desk");
    item.append(el("span", "who", Onyx.T("adviser_desk_you")));
    const said = el("p", "said", text);
    said.dir = "auto";
    item.append(said);
    return item;
  }

  function scrollDown() {
    $("thread").scrollTop = $("thread").scrollHeight;
  }

  async function ask(event) {
    event.preventDefault();
    const text = $("question").value;
    if (!text.trim() || $("ask").disabled) return;
    $("notice").replaceChildren();
    setBusy(true);
    try {
      if (!deskId) {  // the first question starts the desk chat
        const started = await Onyx.call("POST", "/staff/api/desk", {subscriber: $("subscriber").value, lang: "en"});
        if (started.status === 401) return signedOut();
        if (started.status !== 200) return Onyx.notice($("notice"), started.data);
        deskId = started.data.id;
        $("subscriber").disabled = true;  // one desk chat is about one customer file
        $("desk-log-link").href = Onyx.logAddress(deskId);  // final order 79: this desk chat's own log
        $("desk-log").hidden = false;
      }
      $("question").value = "";
      $("thread").append(question(text));
      scrollDown();
      const r = await Onyx.call("POST", "/staff/api/chat/" + deskId + "/ask_adviser", {text: text});
      if (r.status === 401) return signedOut();
      const answer = el("li", "desk-answer");
      const box = el("div", "adviser");
      Onyx.drawAdviser(box, r.data);
      answer.append(box);
      $("thread").append(answer);
      scrollDown();
    } finally {
      setBusy(false);
    }
  }

  function signedOut() {
    if (timer) clearInterval(timer);
    timer = null;
    newChat();
    $("desk-chats").hidden = true;
    $("desk-chat").hidden = true;
    $("who").hidden = true;
    $("sign-in-form").hidden = false;
  }

  function signedIn(name) {
    $("who-name").textContent = name;
    $("who").hidden = false;
    $("sign-in-form").hidden = true;
    $("desk-chats").hidden = false;
    $("desk-chat").hidden = false;
    refreshChats();
    if (!timer) timer = setInterval(refreshChats, Onyx.casesPeriod);
  }

  async function init() {
    await Onyx.loadText();
    document.title = Onyx.T("adviser_desk_title");
    const roster = await Onyx.call("GET", "/api/roster");
    (roster.data.names || []).forEach((name) => {
      const option = el("option", "", name);
      option.value = name;
      $("name").append(option);
    });
    const options = await Onyx.call("GET", "/api/options");
    (options.data.subscribers || []).forEach((id) => {
      const option = el("option", "", id);
      option.value = id;
      $("subscriber").append(option);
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
    $("new-chat").addEventListener("click", newChat);
    $("ask-form").addEventListener("submit", ask);
    // Enter alone sends, through the form's own submit, as the Ask button does; Shift and Enter is a new line. The same
    // key checks as the customer page (final order 34): nothing while a word is being composed, nothing while the box
    // is empty or Ask is disabled or hidden.
    $("question").addEventListener("keydown", (event) => {
      if (event.key !== "Enter" || event.shiftKey || event.ctrlKey || event.altKey || event.metaKey) return;
      if (event.isComposing || event.keyCode === 229) return;
      event.preventDefault();
      if (!$("question").value.trim() || $("ask").disabled || $("ask").hidden) return;
      $("ask-form").requestSubmit($("ask"));
    });
    const me = await Onyx.call("GET", "/staff/api/me");
    if (me.status === 200) signedIn(me.data.name);
    else signedOut();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
