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

  function block(parent, b) {
    if (b.t === "h") parent.appendChild(el("h3", b.text));
    else if (b.t === "h2") parent.appendChild(el("h3", b.text));
    else if (b.t === "p") parent.appendChild(el("p", b.text));
    else if (b.t === "ul") { var u = el("ul"); b.items.forEach(function (i) { u.appendChild(el("li", i)); }); parent.appendChild(u); }
    else if (b.t === "rules") rules(parent, b);
    else if (b.t === "link") { var p = el("p"); var a = el("a", b.text); a.href = b.href; p.appendChild(a); parent.appendChild(p); }
    else if (b.t === "src") {
      var s = el("p"); s.className = "src"; s.appendChild(document.createTextNode(data.source + " "));
      b.paths.forEach(function (path, i) { if (i) s.appendChild(document.createTextNode(", ")); inline(s, "`" + path + "`"); });
      if (b.design) s.appendChild(document.createTextNode((b.paths.length ? ", " : "") + b.design));
      if (b.team) s.appendChild(document.createTextNode((b.paths.length ? ". " : "") + b.team));
      if (b.run) s.appendChild(document.createTextNode(" " + b.run));
      parent.appendChild(s);
    } else if (b.t === "table") {
      var t = el("table");
      if (b.columns.length >= 3) t.className = "cols";  // final order 65: one block per row on a phone
      if (b.columns.length) {
        var hr = el("tr"); b.columns.forEach(function (c) { hr.appendChild(el("th", c)); });
        var th = el("thead"); th.appendChild(hr); t.appendChild(th);
      }
      var tb = el("tbody");
      b.rows.forEach(function (row, ri) {
        var tr = el("tr");
        row.forEach(function (c, ci) {
          if (b.links && ci === b.links.col) {  // final order 49: a document name is a link, the rest plain text
            var td = el("td");
            b.links.rows[ri].forEach(function (part) { if (typeof part === "string") inline(td, part); else link(td, part.text, part.url); });
            tr.appendChild(td);
          } else if (b.notes && ci === b.notes.col && b.notes.rows[ri]) {  // final order 64: who ITU's report names
            var tn = el("td", c); var who = el("span", b.notes.rows[ri]); who.className = "who"; tn.appendChild(who);
            tr.appendChild(tn);
          } else if (b.quotes && ci === b.quotes.col) {  // final order 68: the quote, a gap, then our plain reading
            var tq = el("td"); var q = el("span", '"' + c + '"'); q.className = "quote"; tq.appendChild(q);
            var x = el("span", b.quotes.rows[ri]); x.className = "plain"; tq.appendChild(x);
            tr.appendChild(tq);
          } else tr.appendChild(el("td", c));
          if (b.columns.length) tr.lastChild.setAttribute("data-col", b.columns[ci]);  // final order 65
        });
        tb.appendChild(tr);
      });
      t.appendChild(tb); parent.appendChild(t);
    }
  }

  // order 42c: the foreign rules table; a link opens in a new tab; a cell of more than six lines shows six and a button
  function link(parent, text, url) {
    if (!url) { parent.appendChild(el("span", text)); return; }
    var a = el("a", text); a.href = url; a.target = "_blank"; a.rel = "noopener noreferrer"; parent.appendChild(a);
  }
  function lines(td, items, fill, word) {
    if (!items.length) { td.appendChild(document.createTextNode("none")); return; }
    var u = el("ul"); u.className = "cell";
    items.forEach(function (it, i) { var li = el("li"); fill(li, it); if (i >= 6) li.hidden = true; u.appendChild(li); });
    td.appendChild(u);
    if (items.length > 6) {
      var more = el("button", word + " " + items.length); more.type = "button"; more.className = "ctl";
      more.addEventListener("click", function () {
        u.querySelectorAll("li").forEach(function (li) { li.hidden = false; }); more.remove();
      });
      td.appendChild(more);
    }
  }
  function rules(parent, b) {
    var t = el("table"); t.className = "rules cols";  // final order 65: one block per row on a phone
    var hr = el("tr"); b.columns.forEach(function (c) { hr.appendChild(el("th", c)); });
    var th = el("thead"); th.appendChild(hr); t.appendChild(th);
    var tb = el("tbody");
    b.rows.forEach(function (r) {
      var tr = el("tr");
      var g = el("td"); g.appendChild(el("b", r.gap.id)); var gl = el("div", r.gap.line); gl.className = "gapline"; g.appendChild(gl);
      tr.appendChild(g);
      var u = el("td");
      lines(u, r.uae, function (li, d) { link(li, d.title, d.url); li.appendChild(document.createTextNode(": " + d.clauses.join(", "))); }, b.show_all);
      tr.appendChild(u);
      var f = el("td");
      lines(f, r.foreign, function (li, it) {
        li.appendChild(el("b", it.who)); li.appendChild(document.createTextNode(" "));
        link(li, it.title, it.url);
        if (it.note) li.appendChild(document.createTextNode(", " + it.note));
        li.appendChild(document.createTextNode(": " + it.clauses.join(", ") + (it.status ? " (" + it.status + ")" : "") + ". "));
        var tag = el("span", it.tag); tag.className = "tag"; li.appendChild(tag);
        if (it.end) li.appendChild(document.createTextNode(". " + it.end + "."));
      }, b.show_all);
      tr.appendChild(f);
      [g, u, f].forEach(function (td, ci) { td.setAttribute("data-col", b.columns[ci]); });  // final order 65
      tb.appendChild(tr);
    });
    t.appendChild(tb); parent.appendChild(t);
  }

  // order 42b: a fold is a heading button and the blocks under it; every fold starts closed
  function fold(parent, id, name, fill) {
    var box = el("div"); box.className = "fold";
    var h = el("h3"); var btn = el("button"); btn.type = "button"; btn.className = "fold-btn";
    btn.setAttribute("aria-expanded", "false"); btn.setAttribute("aria-controls", id);
    var n = el("span", name); n.className = "fold-name"; btn.appendChild(n); h.appendChild(btn); box.appendChild(h);
    var body = el("div"); body.className = "fold-body"; body.id = id; body.hidden = true; fill(body); box.appendChild(body);
    btn.addEventListener("click", function () { set(btn, btn.getAttribute("aria-expanded") !== "true"); });
    parent.appendChild(box);
  }
  function set(btn, open) {
    btn.setAttribute("aria-expanded", open ? "true" : "false");
    document.getElementById(btn.getAttribute("aria-controls")).hidden = !open;
  }

  function node(n, extra) {
    var d = el("div"); d.className = "node" + (extra || "");
    d.appendChild(el("b", n.code));
    if (n.name) { var nm = el("span", n.name); nm.className = "nm"; d.appendChild(nm); }
    var tx = el("span", n.text); tx.className = "tx"; d.appendChild(tx);
    return d;
  }

  function drawing(section) {
    var dr = section.drawing;
    if (!dr) return;
    if (dr.kind === "y3172") {
      var fig = el("figure"); fig.className = "drawing";
      var row = el("div"); row.className = "y3172";
      dr.nodes.forEach(function (n, i) {
        if (i) { var a = el("span", "\u2192"); a.className = "arrow"; a.setAttribute("aria-hidden", "true"); row.appendChild(a); }
        row.appendChild(node(n, n.code === dr.main ? " main" : ""));
      });
      fig.appendChild(row); fig.appendChild(node(dr.wide, " wide"));
      var cap = el("figcaption", dr.caption); cap.className = "caption"; fig.appendChild(cap);
      pane.appendChild(fig);
    } else if (dr.kind === "map") {
      var m = el("figure"); m.className = "drawing map";
      var hint = el("p", data.map_hint); hint.className = "map-hint"; m.appendChild(hint);  // final order 65: a phone
      var frame = el("div"); frame.className = "map-frame"; m.appendChild(frame);
      frame.innerHTML = dr.svg; // made by the build from the map source file; no outside input
      var c = el("figcaption", dr.caption); c.className = "caption"; m.appendChild(c);
      pane.appendChild(m);
    }
  }

  // order 58: every run of digits in the short line, with its "%" when it has one, is bold; no word or figure changes
  function numbers(p) {
    Array.prototype.slice.call(p.childNodes).forEach(function (n) {
      if (n.nodeType !== 3) return;
      var parts = n.data.split(/(\d+%?)/);
      if (parts.length < 2) return;
      var f = document.createDocumentFragment();
      parts.forEach(function (part, i) {
        if (part) f.appendChild(i % 2 ? el("b", part) : document.createTextNode(part));
      });
      p.replaceChild(f, n);
    });
  }

  function render(section) {
    pane.textContent = "";
    pane.appendChild(el("h2", section.menu));
    section.lead.forEach(function (i) {
      var b = section.blocks[i];
      if (b.t === "h" || b.t === "h2") { var l = el("p", b.text); l.className = "lead"; pane.appendChild(l); }
    });
    var sh = el("p", section.short); sh.className = "short"; numbers(sh); pane.appendChild(sh);
    if (section.tiles.length) {
      var tl = el("ul"); tl.className = "tiles";
      section.tiles.forEach(function (t) {
        var li = el("li"); li.className = "tile"; li.appendChild(el("b", t[0])); li.appendChild(el("span", t[1])); tl.appendChild(li);
      });
      pane.appendChild(tl);
    }
    drawing(section);
    var ctl = el("div"); ctl.className = "controls";
    [[data.open_all, true], [data.close_all, false]].forEach(function (pair) {
      var b = el("button", pair[0]); b.type = "button"; b.className = "ctl";
      b.addEventListener("click", function () { pane.querySelectorAll(".fold-btn").forEach(function (f) { set(f, pair[1]); }); });
      ctl.appendChild(b);
    });
    pane.appendChild(ctl);
    var dr = section.drawing;  // order 58: the buttons sit above the first fold, so above the map's fold too
    if (dr && dr.kind === "map") {
      fold(pane, "fold-" + section.id + "-map", dr.fold, function (body) {
        var ol = el("ol"); dr.lines.forEach(function (l) { ol.appendChild(el("li", l)); }); body.appendChild(ol);
      });
    }
    section.folds.forEach(function (f, n) {
      fold(pane, "fold-" + section.id + "-" + n, f.name, function (body) {
        f.blocks.forEach(function (i) { if (i !== f.heading) block(body, section.blocks[i]); });
      });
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
