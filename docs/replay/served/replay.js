
(function () {
  // with scripts off, every step shows (CHAT_CSS, html:not(.js))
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
    all(".run, .run-tech, .run-info").forEach(function (el) {
      el.classList.toggle("on", el.dataset.sid === sid && (el.dataset.lang === lang || !has));
    });
    all(".langs button").forEach(function (el) { el.classList.toggle("on", el.dataset.lang === lang); });
    document.body.classList.toggle("lang-ar", lang === "ar");
    document.body.classList.toggle("story-open", !!sid);
    var list = steps(), nav = document.getElementById("stepnav");
    document.body.classList.toggle("no-steps", !!sid && !list.length);
    index = Math.max(0, Math.min(index, list.length - 1));
    list.forEach(function (el, i) { el.classList.toggle("on", i === index); });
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
  function open(at) { stop(); sid = at; index = 0; show(); window.scrollTo(0, 0); }
  function back() {
    stop(); sid = null; index = 0;
    if (window.location.hash) { history.replaceState(null, "", window.location.pathname + window.location.search); }
    show(); window.scrollTo(0, 0);
  }
  all(".picker button.pick").forEach(function (el) {
    el.addEventListener("click", function () { open(el.dataset.sid); });
  });
  all("button.back").forEach(function (el) { el.addEventListener("click", back); });
  all(".langs button").forEach(function (el) {
    el.addEventListener("click", function () { lang = el.dataset.lang; show(); });
  });
  document.getElementById("prev").addEventListener("click", function () { move(-1); });
  document.getElementById("next").addEventListener("click", function () { move(1); });
  document.getElementById("pause").addEventListener("click", function () { if (timer) { stop(); } else { play(); } show(); });
  document.addEventListener("keydown", function (ev) {
    if (ev.target && ev.target.tagName === "INPUT") { return; }
    if (ev.key === "ArrowRight") { move(1); }
    else if (ev.key === "ArrowLeft") { move(-1); }
    else if (ev.key === "p" || ev.key === "P") {
      if (!sid) { open("S1"); }
      if (timer) { stop(); } else { play(); }
      show();
    }
    else if (ev.key === "Escape") { back(); }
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
    if (!h || ids.indexOf(at) < 0) { sid = null; index = 0; return false; }
    sid = at; index = n - 1;
    return true;
  }
  function land() { fromHash(); show(); window.scrollTo(0, 0); }
  window.addEventListener("hashchange", land);
  land();
})();
