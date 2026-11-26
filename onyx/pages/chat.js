"use strict";
// Final order 25a: the customer's chat. It asks the server for news about every 1.5 seconds.
(() => {
  const $ = (id) => document.getElementById(id);
  let chatId = null;
  let maxChars = 1000;
  let shown = -1;

  function count() {
    $("counter").textContent = $("message").value.length + " / " + maxChars;
  }

  function render(view) {
    if (view.lang && view.lang !== Onyx.lang()) {  // final order 25b-1: labels follow the chat's language
      Onyx.setLang(view.lang);
      document.title = Onyx.T("customer_title");
      shown = -1;
    }
    controls(view);
    if (view.lines.length !== shown) {
      $("lines").replaceChildren(...view.lines.map(Onyx.line));
      shown = view.lines.length;
      const last = $("lines").lastElementChild;
      if (last) last.scrollIntoView({block: "end"});
    }
    $("phone-code").textContent = view.code || Onyx.T("phone_empty");
    $("busy").hidden = !view.busy;
    if (view.closed) Onyx.notice($("notice"), {notice: "chat_closed", line: view.closing_line});
  }

  // Final order 25b-1, B.3 and B.5: each control only while it is needed. The offer box and "I accept the terms" while
  // the open sale waits for the acceptance; the demo phone, the code entry and "Send a new code" while it waits for the
  // code; the complaint button until the chat is with staff. Every value is put on the page as text.
  function controls(view) {
    const needs = view.needs || {};
    const offer = needs.terms;
    $("offer").hidden = !offer;
    if (offer) {
      $("offer-item").textContent = offer.item;
      $("offer-price").textContent = Onyx.T("offer_price_value").replace("{price}", offer.price);
      $("offer-term").textContent = offer.term;
    }
    $("code-box").hidden = !needs.code;
    $("complain").hidden = Boolean(view.with_staff);
  }

  async function poll() {
    if (!chatId) return;
    const r = await Onyx.call("GET", "/api/chat/" + chatId);
    if (r.status === 200) render(r.data);
    else Onyx.notice($("notice"), r.data);
  }

  async function answer(r) {
    if (r.status === 200 && !r.data.notice) $("notice").replaceChildren();
    else Onyx.notice($("notice"), r.data);
    await poll();
  }

  async function start(event) {
    event.preventDefault();
    const r = await Onyx.call("POST", "/api/chat", {subscriber: $("subscriber").value, lang: $("lang").value});
    if (r.status !== 200) {
      Onyx.notice($("notice"), r.data);
      return;
    }
    chatId = r.data.id;
    maxChars = r.data.max_chars;
    $("start-form").hidden = true;
    $("chat").hidden = false;
    count();
    render(r.data);
    setInterval(poll, 1500);
  }

  async function say(event) {
    event.preventDefault();
    const text = $("message").value;
    if (!text.trim()) return;
    $("send").disabled = true;
    $("message").value = "";
    count();
    const pending = Onyx.call("POST", "/api/chat/" + chatId + "/say", {text: text});
    setTimeout(poll, 300);
    await answer(await pending);
    $("send").disabled = false;
  }

  async function act(name, body) {
    await answer(await Onyx.call("POST", "/api/chat/" + chatId + "/" + name, body));
  }

  async function init() {
    await Onyx.loadText();
    document.title = Onyx.T("customer_title");
    const r = await Onyx.call("GET", "/api/options");
    (r.data.subscribers || []).forEach((id) => {
      const option = Onyx.el("option", "", id);
      option.value = id;
      $("subscriber").append(option);
    });
    [["en", "lang_en"], ["ar", "lang_ar"]].forEach(([value, key]) => {
      const option = Onyx.el("option", "", Onyx.T(key));
      option.value = value;
      $("lang").append(option);
    });
    $("lang").addEventListener("change", () => {  // final order 25b-1: before the start the picker sets the language
      Onyx.setLang($("lang").value);
      document.title = Onyx.T("customer_title");
    });
    maxChars = r.data.max_chars || maxChars;
    $("start-form").addEventListener("submit", start);
    $("say-form").addEventListener("submit", say);
    $("message").addEventListener("input", count);
    $("send-code").addEventListener("click", () => act("send_otp", {}));
    $("code-form").addEventListener("submit", (event) => {
      event.preventDefault();
      const code = $("code").value.trim();
      $("code").value = "";
      act("submit_otp", {code: code});
    });
    $("accept").addEventListener("click", () => act("accept_terms", {}));
    $("complain").addEventListener("click", () => act("file_complaint", {}));
  }

  document.addEventListener("DOMContentLoaded", init);
})();
