"use strict";
// Final order 40: the adviser desk. A signed-in staff member asks the adviser alone, on a customer file they pick. Each
// answer is the staff page's own ask_adviser, through the gate as there, drawn by the staff page's own function
// (Onyx.drawAdviser, staff.js). No customer chat, no case panel. One desk chat is one session; "New chat" starts another.
(() => {
  const $ = (id) => document.getElementById(id);
  const el = Onyx.el;
  let deskId = null;

  function setBusy(busy) {
    $("question").disabled = busy;
    $("ask").disabled = busy;
    $("busy").hidden = !busy;
  }

  function newChat() {
    deskId = null;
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
    newChat();
    $("desk-chat").hidden = true;
    $("who").hidden = true;
    $("sign-in-form").hidden = false;
  }

  function signedIn(name) {
    $("who-name").textContent = name;
    $("who").hidden = false;
    $("sign-in-form").hidden = true;
    $("desk-chat").hidden = false;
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
