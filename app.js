/* مملكة الحواديت — app logic (vanilla, offline-first) */
(function () {
  var CATS = ["الكل", "حيوانات", "قيم وأخلاق", "مغامرات", "قصص قبل النوم", "تعليمي"];
  var LS_FAV = "mk_favs_v1", LS_PROG = "mk_progress_v1";
  var state = { cat: "الكل", story: null, page: 0, playing: false, auto: true };
  var SITE = "https://elsayed1334.github.io/mamlakat-alhawadit/";
  var BASE = (location.protocol === "file:") ? SITE : "";
  var ASSET_V = "?v=101";
  function asset(p) { return p ? (BASE + p + (p.indexOf("?") < 0 ? ASSET_V : "")) : p; }
  var audio = new Audio();
  audio.preload = "metadata";

  function $(id) { return document.getElementById(id); }
  function arNum(n) { return String(n).replace(/\d/g, function (d) { return "٠١٢٣٤٥٦٧٨٩"[+d]; }); }
  function pageWord(n) {
    var w = { 1: "صفحة واحدة", 2: "صفحتين", 3: "تلات صفحات", 4: "أربع صفحات", 5: "خمس صفحات",
              6: "ست صفحات", 7: "سبع صفحات", 8: "تمن صفحات", 9: "تسع صفحات", 10: "عشر صفحات" };
    return w[n] || (arNum(n) + " صفحة");
  }
  function favs() { try { return JSON.parse(localStorage.getItem(LS_FAV) || "[]"); } catch (e) { return []; } }
  function isFav(id) { return favs().indexOf(id) >= 0; }
  function toggleFav(id) {
    var f = favs(), i = f.indexOf(id);
    if (i >= 0) f.splice(i, 1); else f.push(id);
    localStorage.setItem(LS_FAV, JSON.stringify(f));
    paintFavCount(); renderGrid(); if (state.story) paintFavBtn();
  }
  function paintFavCount() { $("favCount").textContent = arNum(favs().length); }
  function progress() { try { return JSON.parse(localStorage.getItem(LS_PROG) || "null"); } catch (e) { return null; } }
  function saveProgress(id, page) { localStorage.setItem(LS_PROG, JSON.stringify({ id: id, page: page })); }

  function storyById(id) { for (var i = 0; i < STORIES.length; i++) if (STORIES[i].id === id) return STORIES[i]; return null; }

  function card(s) {
    var fav = isFav(s.id);
    return '<div class="card" data-id="' + s.id + '">' +
      '<img class="cover" loading="lazy" src="' + asset(s.thumb || s.cover) + '" alt="' + s.title + '">' +
      '<button class="fav" data-fav="' + s.id + '" aria-label="مفضلة"><svg class="ic"><use href="#i-heart-' + (fav ? "f" : "o") + '"/></svg></button>' +
      '<div class="bar"><span>' + s.title + '</span><small>' + s.cat + " · " + pageWord(s.pages.length) + "</small></div>" +
      '</div>';
  }

  function renderChips() {
    $("chips").innerHTML = CATS.map(function (c) {
      return '<button class="chip' + (c === state.cat ? " on" : "") + '" data-cat="' + c + '">' + c + "</button>";
    }).join("");
  }

  function renderGrid() {
    var list = STORIES.filter(function (s) { return state.cat === "الكل" || s.cat === state.cat; });
    $("grid").innerHTML = list.map(card).join("");
    $("empty").classList.toggle("hidden", list.length > 0);
    var f = STORIES.filter(function (s) { return isFav(s.id); });
    $("gridFav").innerHTML = f.map(card).join("");
    $("emptyFav").classList.toggle("hidden", f.length > 0);
  }

  function renderContinue() {
    var p = progress();
    if (!p) { $("continueCard").classList.add("hidden"); return; }
    var s = storyById(p.id);
    if (!s || p.page <= 0 || p.page >= s.pages.length) { $("continueCard").classList.add("hidden"); return; }
    $("contImg").src = asset(s.cover);
    $("contTitle").textContent = s.title;
    $("contPage").textContent = "وصلت لصفحة " + arNum(p.page) + " من " + arNum(s.pages.length);
    $("continueCard").classList.remove("hidden");
    $("continueCard").onclick = function () { openStory(s.id, p.page); };
  }

  /* ---------- reader ---------- */
  function openStory(id, page) {
    var s = storyById(id); if (!s) return;
    state.story = s; state.page = page || 0; state.playing = false;
    if (history.replaceState) history.replaceState(null, "", "#" + id + "/" + state.page);
    $("reader").classList.remove("hidden");
    document.body.style.overflow = "hidden";
    $("rTitle").textContent = s.title;
    paintFavBtn(); paintPage();
  }

  function closeReader() {
    stopAudio();
    $("reader").classList.add("hidden");
    document.body.style.overflow = "";
    state.story = null;
    if (history.replaceState) history.replaceState(null, "", location.pathname + location.search);
    renderContinue();
  }

  function paintFavBtn() { $("rFav").innerHTML = '<svg class="ic"><use href="#i-heart-' + (isFav(state.story.id) ? "f" : "o") + '"/></svg>'; }

  function paintPage() {
    var s = state.story, n = s.pages.length;
    var onStart = state.page === 0;
    var onEnd = state.page > n;
    var pg = onStart ? null : s.pages[state.page - 1];

    $("startCard").classList.toggle("hidden", !onStart);
    $("moralCard").classList.toggle("hidden", !onEnd);
    $("startTitle").textContent = s.title;
    $("startCat").textContent = s.cat + " · " + pageWord(n);

    if (onStart) { $("pageImg").src = asset(s.cover); }
    else if (onEnd) { $("pageImg").src = asset(s.pages[n - 1].img); $("moralTxt").textContent = s.moral; }
    else {
      $("pageImg").src = asset(pg.img);
      var pre = s.pages[state.page];
      if (pre) {
        var im = new Image(); im.src = asset(pre.img);
        if (pre.audio && !pre.__pre) { pre.__pre = new Audio(); pre.__pre.preload = "metadata"; pre.__pre.src = asset(pre.audio); }
      }
    }

    var dots = "";
    for (var i = 0; i <= n; i++) dots += '<i class="dot' + (i === state.page ? " on" : "") + '"></i>';
    $("dots").innerHTML = dots;

    paintPlay();

    // الصوت: زرار التشغيل بيختفي لو الصفحة مفيهاش ملف صوت (دفعات لسه مستنية صوت الراوي)
    var pageHasAudio = !!(pg && pg.audio), storyHasAudio = false;
    for (var k = 0; k < n; k++) { if (s.pages[k].audio) { storyHasAudio = true; break; } }
    // ملف صوت واحد للحدوتة كلها (s.audio) — الأولوية له على ملفات الصفحات
    var oneFile = !!s.audio;
    if ($("playBtn")) $("playBtn").style.visibility = (pageHasAudio || oneFile) ? "" : "hidden";
    if ($("listenBtn")) $("listenBtn").style.visibility = (storyHasAudio || oneFile) ? "" : "hidden";
    if ($("againBtn")) $("againBtn").style.visibility = (storyHasAudio || oneFile) ? "" : "hidden";

    if (!onStart && !onEnd) saveProgress(s.id, state.page);
    else if (onEnd) saveProgress(s.id, n);
  }

  function go(delta) {
    var s = state.story; if (!s) return;
    var target = state.page + delta;
    if (target < 0) target = 0;
    if (target > s.pages.length) target = s.pages.length;
    state.page = target;
    stopAudio(); paintPage();
    if (state.auto && !s.audio && target >= 1 && target <= s.pages.length) play();
  }

  function play() {
    var s = state.story; if (!s) return;
    if (s.audio) {
      if (state.page < 1) { state.page = 1; paintPage(); }
      audio.src = asset(s.audio);
      var one = audio.play();
      if (one && one.catch) one.catch(function () { state.playing = false; paintPlay(); });
      state.playing = true; paintPlay();
      return;
    }
    if (state.page < 1) { state.page = 1; paintPage(); }
    if (state.page > s.pages.length) return;
    var pg = s.pages[state.page - 1];
    if (!pg || !pg.audio) return;
    audio.src = asset(pg.audio);
    var pr = audio.play();
    if (pr && pr.catch) pr.catch(function () { state.playing = false; paintPlay(); });
    state.playing = true; paintPlay();
  }
  function paintPlay() {
    $("playBtn").innerHTML = '<svg class="ic"><use href="#i-' + (state.playing ? "pause" : "audio") + '"/></svg>';
    $("playBtn").classList.toggle("playing", state.playing);
  }
  function stopAudio() { try { audio.pause(); audio.currentTime = 0; } catch (e) { } state.playing = false; paintPlay(); }
  function togglePlay() { if (state.playing) stopAudio(); else play(); }

  audio.addEventListener("ended", function () {
    state.playing = false;
    if (state.story && state.story.audio) { paintPlay(); return; }
    if (state.auto && state.story && state.page < state.story.pages.length) go(1);
    else paintPlay();
  });

  /* ---------- share ---------- */
  function share() {
    var s = state.story; if (!s) return;
    var text = s.title + " — حكاية من مملكة الحواديت 👑";
    var url = location.href.split("#")[0];
    if (navigator.share) {
      navigator.share({ title: s.title, text: text, url: url }).catch(function () { });
    } else if (navigator.clipboard) {
      navigator.clipboard.writeText(text + " " + url).then(function () { toast("تم نسخ اللينك 📋"); });
    }
  }
  function toast(msg) {
    var t = document.createElement("div");
    t.textContent = msg;
    t.style.cssText = "position:fixed;bottom:90px;right:50%;transform:translateX(50%);background:#2b2118;color:#fff;" +
      "padding:10px 18px;border-radius:14px;font-weight:800;z-index:99;font-size:13px";
    document.body.appendChild(t);
    setTimeout(function () { t.remove(); }, 1800);
  }

  /* ---------- support: copy STC Pay ---------- */
  function legacyCopy(txt, done) {
    var ta = document.createElement("textarea");
    ta.value = txt; ta.setAttribute("readonly", "");
    ta.style.cssText = "position:fixed;top:-1000px;left:-1000px;opacity:0";
    document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); done(); } catch (err) { toast("رقم STC Pay: " + txt); }
    ta.remove();
  }
  var stcBtn = document.getElementById("copyStc");
  if (stcBtn) stcBtn.addEventListener("click", function () {
    var num = "0509384995";
    var done = function () { toast("تم نسخ رقم STC Pay 📋"); };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(num).then(done).catch(function () { legacyCopy(num, done); });
    } else { legacyCopy(num, done); }
  });

  /* ---------- events ---------- */
  document.addEventListener("click", function (e) {
    var el = e.target.closest ? e.target.closest("[data-cat],[data-fav],[data-id]") : null;
    if (!el) return;
    if (el.hasAttribute("data-cat")) { state.cat = el.getAttribute("data-cat"); renderChips(); renderGrid(); return; }
    if (el.hasAttribute("data-fav")) { e.stopPropagation(); toggleFav(el.getAttribute("data-fav")); return; }
    if (el.hasAttribute("data-id")) { openStory(el.getAttribute("data-id"), 0); }
  });

  $("rBack").onclick = closeReader;
  $("nextBtn").onclick = function () { go(1); };
  $("prevBtn").onclick = function () { go(-1); };
  $("playBtn").onclick = togglePlay;
  $("rFav").onclick = function () { toggleFav(state.story.id); };
  $("startBtn").onclick = function () { state.page = 1; paintPage(); play(); };
  $("listenBtn").onclick = function () { state.page = 1; paintPage(); play(); };
  $("againBtn").onclick = function () { state.page = 1; paintPage(); play(); };
  $("nextStoryBtn").onclick = function () {
    var list = STORIES.filter(function (s) { return state.cat === "الكل" || s.cat === state.cat; });
    var i = list.findIndex(function (s) { return s.id === state.story.id; });
    var next = list[(i + 1) % list.length];
    if (next) openStory(next.id, 0);
  };
  $("favTop").onclick = function () {
    $("favs").classList.remove("hidden"); $("home").classList.add("hidden");
    renderGrid(); window.scrollTo(0, 0);
  };
  $("backHome").onclick = function () {
    $("favs").classList.add("hidden"); $("home").classList.remove("hidden"); renderContinue();
  };

  /* swipe */
  (function () {
    var x0 = 0, y0 = 0, moved = false;
    var stage = $("stage");
    stage.addEventListener("touchstart", function (e) {
      x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; moved = false;
    }, { passive: true });
    stage.addEventListener("touchend", function (e) {
      var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.4) {
        moved = true;
        if (dx < 0) go(1); else go(-1);
      }
    }, { passive: true });
  })();

  document.addEventListener("keydown", function (e) {
    if ($("reader").classList.contains("hidden")) return;
    if (e.key === "ArrowLeft") go(1);
    if (e.key === "ArrowRight") go(-1);
    if (e.key === "Escape") closeReader();
  });

  /* init */
  renderChips(); renderGrid(); renderContinue(); paintFavCount();
  if ("serviceWorker" in navigator && location.protocol === "https:") {
    navigator.serviceWorker.register("sw.js").catch(function () { });
  }
  function fromHash() {
    var h = (location.hash || "").replace("#", "");
    if (!h) return;
    var parts = h.split("/"), s = storyById(parts[0]);
    if (s) openStory(parts[0], parseInt(parts[1] || "0", 10) || 0);
  }
  fromHash();

  window.__mkShare = share;
  var shareBtn = document.createElement("button");
  shareBtn.className = "iconbtn"; shareBtn.title = "مشاركة";
  shareBtn.innerHTML = '<svg class="ic"><use href="#i-share"/></svg>';
  shareBtn.onclick = share;
  document.querySelector(".rbar").insertBefore(shareBtn, $("rFav"));
})();
