
(function () {
  // Task 56c: Previous / Next sit under the current step; Present plays a scenario from step 1, one step every 15 s
  // Task 56e item 5: the page opens on the cards; with scripts off, every step shows (CHAT_CSS, html:not(.js))
  document.documentElement.classList.add("js");
  var sid = null, lang = "en", index = 0, timer = null, SECS = 15;
  function all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function steps() {
    if (!sid) { return []; }
    var run = document.querySelector('.run[data-sid="' + sid + '"][data-lang="' + lang + '"]') ||
      document.querySelector('.run[data-sid="' + sid + '"]');
    return run ? all(".step", run) : [];
  }
  function show() {
    all(".scenario, .whatif").forEach(function (el) { el.classList.toggle("on", el.dataset.sid === sid); });
    var has = document.querySelector('.run[data-sid="' + sid + '"][data-lang="' + lang + '"]');
    all(".run, .run-tech").forEach(function (el) {
      el.classList.toggle("on", el.dataset.sid === sid && (el.dataset.lang === lang || !has));
    });
    all(".picker button.pick").forEach(function (el) { el.classList.toggle("on", el.dataset.sid === sid); });
    all(".langs button").forEach(function (el) { el.classList.toggle("on", el.dataset.lang === lang); });
    document.body.classList.toggle("lang-ar", lang === "ar");
    var list = steps(), nav = document.getElementById("stepnav");
    index = Math.max(0, Math.min(index, list.length - 1));
    list.forEach(function (el, i) { el.classList.toggle("on", i === index); });
    document.body.classList.toggle("first", index === 0);
    document.body.classList.toggle("on-cards", !sid);
    if (list.length) { list[index].appendChild(nav); }
    nav.style.display = list.length ? "" : "none";
    document.getElementById("count").textContent = list.length ? "Step " + (index + 1) + " of " + list.length : "";
    document.getElementById("pause").textContent = timer ? "Pause" : "Play";
  }
  function move(delta) {
    var list = steps();
    if (delta > 0 && index >= list.length - 1) { stop(); show(); return; }
    index += delta;
    show();
  }
  function stop() { if (timer) { clearInterval(timer); timer = null; } }
  function play() { stop(); timer = setInterval(function () { move(1); }, SECS * 1000); }
  function present(on) {
    document.body.classList.toggle("present", on);
    if (on) { play(); } else { stop(); sid = null; index = 0; }
    show();
    if (on) { window.scrollTo(0, 0); }
  }
  all(".picker button.pick").forEach(function (el) {
    el.addEventListener("click", function () { stop(); sid = el.dataset.sid; index = 0; show(); });
  });
  all(".picker button.present").forEach(function (el) {
    el.addEventListener("click", function () { sid = el.dataset.sid; index = 0; present(true); });
  });
  all(".langs button").forEach(function (el) {
    el.addEventListener("click", function () { lang = el.dataset.lang; show(); });
  });
  document.getElementById("prev").addEventListener("click", function () { move(-1); });
  document.getElementById("next").addEventListener("click", function () { move(1); });
  document.getElementById("pause").addEventListener("click", function () { if (timer) { stop(); } else { play(); } show(); });
  document.getElementById("exit").addEventListener("click", function () { present(false); });
  document.addEventListener("keydown", function (ev) {
    if (ev.target && ev.target.tagName === "INPUT") { return; }
    if (ev.key === "ArrowRight") { move(1); }
    else if (ev.key === "ArrowLeft") { move(-1); }
    else if (ev.key === "p" || ev.key === "P") {
      if (!sid) { sid = "S1"; index = 0; }
      present(!document.body.classList.contains("present"));
    }
    else if (ev.key === "Escape") { present(false); }
  });
  // Final order 71: the address ending opens one story at one step: #S2 (step 1), #S2-3 (step 3), #model-down-S2;
  // anything else shows the cards. The ending is only compared with the stories' own names, never put in a selector.
  function fromHash() {
    var h = "", ids = all(".scenario, .whatif").map(function (el) { return el.dataset.sid; }), at, n = 1, m;
    try { h = decodeURIComponent(window.location.hash.slice(1)); } catch (e) { h = ""; }
    at = h;
    m = /^(.+)-(\d+)$/.exec(h);
    if (ids.indexOf(h) < 0 && m && ids.indexOf(m[1]) >= 0) { at = m[1]; n = parseInt(m[2], 10); }
    stop();
    document.body.classList.remove("present");
    if (!h || ids.indexOf(at) < 0) { sid = null; index = 0; return false; }
    sid = at; index = n - 1;
    return true;
  }
  function place() {  // the named step (or the story when no step is named) just under the header when it is pinned
    var on = document.querySelector(".scenario.on, .whatif.on"), step = steps()[index], head = document.querySelector("header");
    if (!on) { return; }
    (step && index > 0 ? step : on).scrollIntoView();
    if (head && window.getComputedStyle(head).position === "sticky") { window.scrollBy(0, -head.offsetHeight); }
  }
  function land() {
    if (fromHash()) { show(); place(); } else { show(); }
  }
  window.addEventListener("hashchange", land);
  window.addEventListener("load", function () { if (sid) { place(); } });  // the browser resets the scroll on load
  land();
})();
