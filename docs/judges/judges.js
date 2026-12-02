(function () {
  "use strict";
  var data = window.JUDGES;
  var items = document.getElementById("items");
  var pane = document.getElementById("pane");
  document.getElementById("title").textContent = data.title;
  document.getElementById("fixed").textContent = data.fixed;

  function inline(parent, text) {
    // backticks show code; everything else is plain text
    String(text).split(/(`[^`]+`)/).forEach(function (part) {
      if (/^`[^`]+`$/.test(part)) {
        var c = document.createElement("code");
        c.textContent = part.slice(1, -1);
        parent.appendChild(c);
      } else if (part) {
        parent.appendChild(document.createTextNode(part));
      }
    });
  }
  function el(tag, text) { var e = document.createElement(tag); if (text !== undefined) inline(e, text); return e; }

  function render(section) {
    pane.textContent = "";
    pane.appendChild(el("h2", section.menu));
    section.blocks.forEach(function (b) {
      if (b.t === "h") pane.appendChild(el("h3", b.text));
      else if (b.t === "h2") pane.appendChild(el("h3", b.text));
      else if (b.t === "p") pane.appendChild(el("p", b.text));
      else if (b.t === "ul") { var u = el("ul"); b.items.forEach(function (i) { u.appendChild(el("li", i)); }); pane.appendChild(u); }
      else if (b.t === "link") { var p = el("p"); var a = el("a", b.text); a.href = b.href; p.appendChild(a); pane.appendChild(p); }
      else if (b.t === "src") {
        var s = el("p"); s.className = "src"; s.appendChild(document.createTextNode(data.source + " "));
        b.paths.forEach(function (path, i) { if (i) s.appendChild(document.createTextNode(", ")); inline(s, "`" + path + "`"); });
        if (b.design) s.appendChild(document.createTextNode((b.paths.length ? ", " : "") + b.design));
        if (b.team) s.appendChild(document.createTextNode((b.paths.length ? ". " : "") + b.team));
        pane.appendChild(s);
      } else if (b.t === "table") {
        var t = el("table");
        if (b.columns.length) {
          var hr = el("tr"); b.columns.forEach(function (c) { hr.appendChild(el("th", c)); });
          var th = el("thead"); th.appendChild(hr); t.appendChild(th);
        }
        var tb = el("tbody");
        b.rows.forEach(function (row) { var tr = el("tr"); row.forEach(function (c) { tr.appendChild(el("td", c)); }); tb.appendChild(tr); });
        t.appendChild(tb); pane.appendChild(t);
      }
    });
    pane.scrollTop = 0;
  }

  var links = [];
  data.sections.forEach(function (s, i) {
    var li = el("li"); var a = el("a", s.menu); a.href = "#" + s.id; a.dataset.id = s.id;
    li.appendChild(a); items.appendChild(li); links.push(a);
    if (i + 1 === data.menu_break_after) { var br = el("li"); br.className = "break"; br.setAttribute("aria-hidden", "true"); items.appendChild(br); }
  });

  function show() {
    var id = location.hash.slice(1);
    var index = 0;
    data.sections.forEach(function (s, i) { if (s.id === id) index = i; });
    links.forEach(function (a, i) { a.setAttribute("aria-current", i === index ? "true" : "false"); });
    render(data.sections[index]);
  }
  window.addEventListener("hashchange", show);
  document.addEventListener("keydown", function (e) {
    if (e.key !== "ArrowDown" && e.key !== "ArrowUp") return;
    if (document.activeElement === pane) return; // the pane scrolls with the arrows when it has the focus
    var id = location.hash.slice(1), index = 0;
    data.sections.forEach(function (s, i) { if (s.id === id) index = i; });
    index = Math.max(0, Math.min(data.sections.length - 1, index + (e.key === "ArrowDown" ? 1 : -1)));
    location.hash = data.sections[index].id;
    links[index].focus();
    e.preventDefault();
  });
  show();
})();
