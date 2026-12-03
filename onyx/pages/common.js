"use strict";
// Final order 25a: shared by both pages. Every label comes from /page_text.json; every text from a person or a model
// is put on the page with textContent, never as page code.
// Final order 25b-1: a label is read in the current language (the staff page stays English); setLang re-labels every
// [data-text] node and sets the page's direction.
const Onyx = (() => {
  let words = {};
  let lang = "en";

  function T(key) {
    return (words[key] && (words[key][lang] || words[key].en)) || key;
  }

  // Final order 36: one label in a named language (the gap line under an adviser answer follows the chat's language).
  function TL(key, inLang) {
    return (words[key] && (words[key][inLang] || words[key].en)) || key;
  }

  // Final order 44 v2: whether a label exists (the account cards read their lines until one is missing).
  function has(key) {
    return Boolean(words[key]);
  }

  function relabel() {
    document.querySelectorAll("[data-text]").forEach((node) => { node.textContent = T(node.dataset.text); });
  }

  function setLang(next) {
    lang = next === "ar" ? "ar" : "en";
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
    relabel();
  }

  async function loadText() {
    const r = await fetch("/page_text.json", {credentials: "same-origin"});
    words = await r.json();
    relabel();
  }

  async function call(method, path, body) {
    const options = {method: method, credentials: "same-origin", headers: {}};
    if (method === "POST") {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body || {});
    }
    let response;
    try {
      response = await fetch(path, options);
    } catch (e) {
      return {status: 0, data: {notice: "error"}};
    }
    let data;
    try {
      data = await response.json();
    } catch (e) {
      data = {notice: "error"};
    }
    return {status: response.status, data: data};
  }

  function el(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function notice(box, data) {
    box.replaceChildren();
    if (!data || !data.notice) return;
    box.append(el("span", "", T(data.notice)));
    if (data.line) box.append(" ", el("span", "", data.line));
    if (data.link) {
      const a = el("a", "", T("runs_link_text"));
      a.href = data.link;
      a.rel = "noopener noreferrer";
      box.append(" ", a);
    }
  }

  function line(entry, staffName) {
    const item = el("li", "line from-" + entry.from);
    // Final order 38b: a staff line shows its person's name (the view's `names`, beside the lines); the name first,
    // then the existing label, joined by a comma in the page's language. The name is isolated so its own direction
    // does not move the label.
    const who = el("span", "who");
    if (entry.from === "staff" && staffName) {
      const name = el("bdi", "", staffName);
      who.append(name, (lang === "ar" ? "\u060C " : ", ") + T("from_staff"));
    } else {
      who.textContent = T("from_" + entry.from);
    }
    item.append(who);
    const said = el("p", "said", entry.text);
    said.dir = "auto";
    item.append(said);
    return item;
  }

  return {T: T, TL: TL, has: has, loadText: loadText, setLang: setLang, lang: () => lang, call: call, el: el, notice: notice,
          line: line};
})();
