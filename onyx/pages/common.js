"use strict";
// Final order 25a: shared by both pages. Every label comes from /page_text.json; every text from a person or a model
// is put on the page with textContent, never as page code.
const Onyx = (() => {
  let words = {};

  function T(key) {
    return (words[key] && words[key].en) || key;
  }

  async function loadText() {
    const r = await fetch("/page_text.json", {credentials: "same-origin"});
    words = await r.json();
    document.querySelectorAll("[data-text]").forEach((node) => { node.textContent = T(node.dataset.text); });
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

  function line(entry) {
    const item = el("li", "line from-" + entry.from);
    item.append(el("span", "who", T("from_" + entry.from)));
    const said = el("p", "said", entry.text);
    said.dir = "auto";
    item.append(said);
    return item;
  }

  return {T: T, loadText: loadText, call: call, el: el, notice: notice, line: line};
})();
