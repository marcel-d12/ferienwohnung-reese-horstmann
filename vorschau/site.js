// Gemeinsames Skript für alle Sprachfassungen. Texte kommen aus window.FEWO (je Seite gesetzt).

// Kontaktdaten für die Anfrage-Knöpfe
var WHATSAPP = "491744283147"; // Mobilnummer international ohne +
var EMAIL = "harz.fewo@web.de";

(function () {
  var T = window.FEWO;

  function $(id) { return document.getElementById(id); }
  function val(id) { return $(id).value; }

  // Titelbild: Jahreszeit nach Datum (gesetzt im <head>), per Knopf umschaltbar
  var root = document.documentElement, tabs = [].slice.call(document.querySelectorAll("[data-set]"));
  function season(s) {
    root.dataset.season = s;
    tabs.forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.set === s)); });
  }
  tabs.forEach(function (b) { b.addEventListener("click", function () { season(b.dataset.set); }); });
  season(root.dataset.season);

  // Feste Nebenkosten in Euro; müssen zu "Gut zu wissen" in build.py passen
  var FEE = 60, TAX = 3, LINEN = 20, MIN_NIGHTS = 2, MAX_GUESTS = 4;

  function nights() {
    var n = (Date.parse(val("bis")) - Date.parse(val("von"))) / 864e5;
    return n > 0 ? n : 0;
  }
  function eur(n) { return T.eur.replace("{}", n); }
  function problem() {
    if (!nights()) return T.err_dates;
    if (nights() < MIN_NIGHTS) return T.err_min;
    if (+val("erw") + +val("kind") > MAX_GUESTS) return T.err_guests;
    return "";
  }
  function showError(force) {
    // Beim Ausfüllen nur echte Widersprüche melden, fehlende Daten erst beim Absenden
    var p = problem();
    if (!force && p === T.err_dates) p = "";
    $("err").textContent = p;
    $("err").hidden = !p;
    return p;
  }
  function costs() {
    var box = $("costs"), n = nights(), adults = +val("erw"), all = adults + +val("kind");
    box.hidden = !n || !!problem();
    box.textContent = "";
    if (box.hidden) return;
    var rows = [[T.fee, FEE], [T.tax + ", " + n + " " + (n === 1 ? T.night : T.nights), TAX * adults * n]];
    if ($("linen").checked) rows.push([T.linen, LINEN * all]);
    rows.push([T.sum, rows.reduce(function (s, r) { return s + r[1]; }, 0)]);
    rows.forEach(function (r) {
      var d = document.createElement("div"), a = document.createElement("span"), b = document.createElement("span");
      a.textContent = r[0]; b.textContent = eur(r[1]);
      d.appendChild(a); d.appendChild(b); box.appendChild(d);
    });
    var note = document.createElement("p");
    note.textContent = T.note;
    box.appendChild(note);
  }

  // Anfrage-Helfer: baut eine fertige Nachricht für WhatsApp oder E-Mail
  function date(v) { return v.split("-").reverse().join("."); }
  function text() {
    var n = nights();
    var t = T.hello + "\n\n" + T.interest + "\n" +
      T.period + ": " + date(val("von")) + " – " + date(val("bis")) + " (" + n + " " + (n === 1 ? T.night : T.nights) + ")\n" +
      T.guests + ": " + val("erw") + " " + T.adults + (+val("kind") ? ", " + val("kind") + " " + (val("kind") === "1" ? T.child : T.children) : "") + "\n";
    if ($("linen").checked) t += T.linen + ": " + T.yes + "\n";
    if (val("msg")) t += "\n" + val("msg") + "\n";
    t += "\n" + T.regards + "\n" + (val("name") || "");
    return t;
  }
  document.querySelectorAll("[data-send]").forEach(function (b) {
    b.addEventListener("click", function () {
      if (showError(true)) { if (!nights()) $(val("von") ? "bis" : "von").focus(); return; }
      if (b.dataset.send === "wa") {
        if (!WHATSAPP) return;
        location.href = "https://wa.me/" + WHATSAPP + "?text=" + encodeURIComponent(text());
      } else {
        location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(T.subject) + "&body=" + encodeURIComponent(text());
      }
    });
  });

  if (!WHATSAPP) {
    // Ohne Nummer nur per E-Mail anfragen
    document.querySelectorAll('[data-send="wa"], .mbar .btn-wa').forEach(function (e) { e.style.display = "none"; });
    document.querySelector('[data-send="mail"]').className = "btn btn-fir";
  }

  var von = $("von"), bis = $("bis"), now = new Date();
  function iso(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function plus(v, n) { var p = v.split("-"); return iso(new Date(+p[0], p[1] - 1, +p[2] + n)); }
  von.min = iso(now);
  bis.min = plus(von.min, MIN_NIGHTS);
  von.addEventListener("change", function () {
    if (!von.value) return;
    bis.min = plus(von.value, MIN_NIGHTS);
    if (bis.value && bis.value < bis.min) bis.value = "";
  });
  $("ask").addEventListener("change", function () { showError(false); costs(); });

  // Fotos groß ansehen: Klick öffnet, Klick aufs Bild zoomt, Pfeile/Wischen blättern, Esc schließt
  var links = [].slice.call(document.querySelectorAll(".foto a"));
  var imgs = links.map(function (l) { return { src: l.href, alt: l.querySelector("img").alt }; });
  var lb = document.getElementById("lb"), big = lb.querySelector("img"), cap = lb.querySelector(".cap"), box = lb.querySelector(".lb-scroll");
  var i = 0, x0 = null, opener = null;
  function show(n) {
    i = (n + imgs.length) % imgs.length;
    lb.classList.remove("zoom");
    big.src = imgs[i].src; big.alt = imgs[i].alt;
    cap.textContent = imgs[i].alt + "  ·  " + (i + 1) + " / " + imgs.length;
  }
  function close() { lb.classList.remove("open"); document.body.style.overflow = ""; if (opener) opener.focus(); }
  links.forEach(function (l, n) {
    l.addEventListener("click", function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      opener = l;
      show(n);
      lb.classList.add("open");
      document.body.style.overflow = "hidden";
      lb.querySelector(".x").focus();
    });
  });
  big.addEventListener("click", function (e) {
    var r = big.getBoundingClientRect(), fx = (e.clientX - r.left) / r.width, fy = (e.clientY - r.top) / r.height;
    lb.classList.toggle("zoom");
    if (lb.classList.contains("zoom")) {
      box.scrollLeft = fx * box.scrollWidth - box.clientWidth / 2;
      box.scrollTop = fy * box.scrollHeight - box.clientHeight / 2;
    }
  });
  box.addEventListener("click", function (e) { if (e.target === box) close(); });
  lb.querySelector(".x").addEventListener("click", close);
  lb.querySelector(".prev").addEventListener("click", function () { show(i - 1); });
  lb.querySelector(".next").addEventListener("click", function () { show(i + 1); });
  document.addEventListener("keydown", function (e) {
    if (!lb.classList.contains("open")) return;
    if (e.key === "Escape") close();
    if (e.key === "Tab") { // Fokus bleibt in der Großansicht
      var bs = [].slice.call(lb.querySelectorAll("button")), at = bs.indexOf(document.activeElement);
      e.preventDefault();
      bs[(at + (e.shiftKey ? -1 : 1) + bs.length) % bs.length].focus();
    }
    if (e.key === "ArrowLeft") show(i - 1);
    if (e.key === "ArrowRight") show(i + 1);
  });
  box.addEventListener("touchstart", function (e) { x0 = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
  box.addEventListener("touchend", function (e) {
    if (x0 === null || lb.classList.contains("zoom")) return;
    var dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 50) show(i + (dx < 0 ? 1 : -1));
    x0 = null;
  });
})();

// Besucherzahl unten im Fuß (GoatCounter; in den GoatCounter-Einstellungen muss
// „Allow adding visitor counts on your website“ aktiv sein, sonst bleibt die Zeile unsichtbar)
(function () {
  var el = document.getElementById("visits");
  if (!el || !el.dataset.gc || !window.fetch) return;
  fetch("https://" + el.dataset.gc + ".goatcounter.com/counter/TOTAL.json")
    .then(function (r) { if (!r.ok) throw 0; return r.json(); })
    .then(function (d) { if (!d || !d.count || d.count === "0") return; el.querySelector("span").textContent = d.count; el.hidden = false; })
    .catch(function () {});
})();
