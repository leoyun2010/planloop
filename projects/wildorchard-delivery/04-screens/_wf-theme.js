/* wildorchard-delivery — A안 테마 스크립트 (_wf-theme-a.css와 함께 쓴다)
   - 아래 탭·사이드바·뒤로 버튼에 Lucide 아이콘을 넣는다.
   - 화면 요소 안의 기호 문자(← ✓ ✕ ↗ ↑ ↓ ⚠ 와 홀로 쓴 ×)를 Lucide 아이콘으로 바꾼다.
     기획 도구 영역(.wf-meta·.pinbar·.note)과 주석 글(.wf-text.sm)은 그대로 둔다. 곱셈 기호 ×는 숫자 사이에 있으면 그대로 둔다.
   - 이모지는 쓰지 않는다. 개별 목업에서 수정하지 말 것. */
(function () {
  var TAB_ICON = { "SCR-007": "shopping-basket", "SCR-011": "receipt", "SCR-013": "book-user", "SCR-016": "circle-user" };
  var NAV_ICON = { "SCR-017": "list-ordered", "SCR-019": "banknote", "SCR-020": "package", "SCR-026": "truck", "SCR-027": "file-up",
                   "SCR-023": "users", "SCR-024": "user-cog", "SCR-025": "settings", "SCR-016": "circle-user" };
  var GLYPH = { "←": "arrow-left", "✓": "check", "✕": "x", "↗": "external-link", "↑": "arrow-up", "↓": "arrow-down", "⚠": "triangle-alert", "⟳": "loader-circle" };
  var SKIP = ".wf-meta, .pinbar, .note, .wf-text.sm, script, style";

  function icon(name, cls) { var i = document.createElement("i"); i.setAttribute("data-lucide", name); i.className = cls || "lu"; return i; }
  function idOf(href) { var m = (href || "").match(/SCR-\d{3}/); return m ? m[0] : ""; }

  function decorate() {
    document.querySelectorAll(".mtabs a").forEach(function (a) {
      var name = TAB_ICON[idOf(a.getAttribute("href"))]; var old = a.querySelector(".ic");
      if (name && old) old.replaceWith(icon(name, "ic"));
    });
    document.querySelectorAll(".gnb a").forEach(function (a) {
      var name = NAV_ICON[idOf(a.getAttribute("href"))]; if (name) a.insertBefore(icon(name), a.firstChild);
    });
    var brand = document.querySelector(".gnb .brand"); if (brand) brand.insertBefore(icon("sprout", "lu brand-lu"), brand.firstChild);
    document.querySelectorAll(".mbar .back").forEach(function (b) { if (b.textContent.trim() === "←") { b.textContent = ""; b.appendChild(icon("arrow-left")); } });

    var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null), nodes = [], n;
    while ((n = walker.nextNode())) { if (/[←✓✕↗↑↓⚠⟳×]/.test(n.nodeValue) && !(n.parentElement && n.parentElement.closest(SKIP))) nodes.push(n); }
    nodes.forEach(function (t) {
      var text = t.nodeValue;
      if (text.trim() === "×") { var x = icon("x"); t.replaceWith(x); return; }       // 홀로 쓴 × = 지우기 버튼
      var frag = document.createDocumentFragment(), buf = "";
      for (var k = 0; k < text.length; k++) {
        var ch = text[k];
        if (GLYPH[ch]) { if (buf) { frag.appendChild(document.createTextNode(buf)); buf = ""; } frag.appendChild(icon(GLYPH[ch])); }
        else buf += ch;
      }
      if (buf) frag.appendChild(document.createTextNode(buf));
      t.replaceWith(frag);
    });
    if (window.lucide) window.lucide.createIcons();
  }

  var s = document.createElement("script");
  s.src = "https://cdn.jsdelivr.net/npm/lucide@0.469.0/dist/umd/lucide.min.js";
  s.onload = function () { if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", decorate); else decorate(); };
  document.head.appendChild(s);
})();
