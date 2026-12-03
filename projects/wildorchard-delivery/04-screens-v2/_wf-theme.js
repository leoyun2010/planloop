/* wildorchard-delivery — A안 테마 스크립트 (_wf-theme-a.css와 함께 쓴다)
   - 아래 탭·사이드바·뒤로 버튼에 Lucide 아이콘을 넣는다.
   - 화면 요소 안의 기호 문자(← ✓ ✕ ↗ ↑ ↓ ⚠ 와 홀로 쓴 ×)를 Lucide 아이콘으로 바꾼다.
     기획 도구 영역(.wf-meta·.pinbar·.note)과 주석 글(.wf-text.sm)은 그대로 둔다. 곱셈 기호 ×는 숫자 사이에 있으면 그대로 둔다.
   - 이모지는 쓰지 않는다. 개별 목업에서 수정하지 말 것. */
(function () {
  var TAB_ICON = { "SCR-008": "shopping-basket", "SCR-007": "store", "SCR-011": "receipt", "SCR-013": "book-user", "SCR-016": "circle-user" };   // D-76: 주문하기 = SCR-008, 상품 보기 = SCR-007
  var NAV_ICON = { "SCR-017": "list-ordered", "SCR-020": "package", "SCR-026": "truck", "SCR-027": "file-up",
                   "SCR-023": "users", "SCR-024": "user-cog", "SCR-025": "settings", "SCR-016": "circle-user",
                   "SCR-046": "tags", "SCR-045": "shopping-bag", "SCR-043": "warehouse", "SCR-044": "package-plus" };
  /* 직접 그린 메뉴 아이콘 — Lucide와 같은 규격(24×24, 선 2px, 둥근 끝, 채움 없음) */
  var NAV_SVG = {
    // 대시보드: 위 넓은 박스 1 + 아래 박스 2
    "SCR-036": '<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="13" width="7" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/>',
    // 담당자 사용 현황: 사용자 관리(user-cog)와 같은 사람 + 톱니 자리에 체크
    "SCR-039": '<circle cx="9" cy="7" r="4"/><path d="M10 15H6a4 4 0 0 0-4 4v2"/><path d="m14 17.5 2.5 2.5L22 14"/>',
    // 공지 관리: 게시판(창) + 줄 + 단순한 연필
    "SCR-033": '<path d="M20 10V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h6"/><path d="M3 8h17"/><path d="M7 12h6"/><path d="M7 16h3"/><path d="M20.3 13.2a1.6 1.6 0 0 1 2.3 2.3L17 21l-3 .8.8-3z"/>',
    // 운영 통계: 꺾인선 그래프(점 4개)만
    "SCR-037": '<circle cx="4" cy="17" r="2"/><circle cx="10" cy="9" r="2"/><circle cx="15" cy="13" r="2"/><circle cx="20" cy="5" r="2"/><path d="M5.2 15.4 8.8 10.6M11.56 10.25l1.88 1.5M16.06 11.3l2.88-4.6"/>',
    // 처리 기록: 문서 + 시계
    "SCR-038": '<path d="M11 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11a2 2 0 0 1 2 2v5"/><path d="M8 8h7"/><path d="M8 12h5"/><path d="M8 16h2"/><circle cx="17.5" cy="17.5" r="4.5"/><path d="M17.5 15.3v2.2l1.5 1"/>'
  };
  function svgIcon(body) {
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    ["viewBox:0 0 24 24", "fill:none", "stroke:currentColor", "stroke-width:2", "stroke-linecap:round", "stroke-linejoin:round", "width:24", "height:24", "class:lu lucide"].forEach(function (p) { var i = p.indexOf(":"); s.setAttribute(p.slice(0, i), p.slice(i + 1)); });
    s.innerHTML = body; return s;
  }
  var GLYPH = { "←": "arrow-left", "✓": "check", "✕": "x", "↗": "external-link", "↑": "arrow-up", "↓": "arrow-down", "⚠": "triangle-alert", "⟳": "loader-circle" };
  var SKIP = ".wf-meta, .pinbar, .note, .wf-text.sm, script, style";

  function icon(name, cls) { var i = document.createElement("i"); i.setAttribute("data-lucide", name); i.className = cls || "lu"; return i; }
  function idOf(href) { var m = (href || "").match(/SCR-\d{3}/); return m ? m[0] : ""; }
  function pageOf(href) { var m = (href || "").match(/(SCR-\d{3}[^/#?]*?)\.html/); return m ? m[1] : ""; }

  function decorate() {
    document.querySelectorAll(".mtabs a").forEach(function (a) {
      var name = TAB_ICON[idOf(a.getAttribute("href"))]; var old = a.querySelector(".ic");
      if (name && old) old.replaceWith(icon(name, "ic"));
    });
    // 담당자 데스크톱 위 메뉴(.dnav): 모바일 아래 탭과 같은 아이콘 (자리표시 네모 .ic 교체)
    document.querySelectorAll(".dsk .dnav a").forEach(function (a) {
      var name = TAB_ICON[idOf(a.getAttribute("data-go") || a.getAttribute("href"))]; var old = a.querySelector(".ic");
      if (name && old) old.replaceWith(icon(name, "ic"));
    });
    document.querySelectorAll(".gnb a").forEach(function (a) {
      var href = a.getAttribute("href"), id = idOf(href), page = pageOf(href);
      if (NAV_SVG[id]) { a.insertBefore(svgIcon(NAV_SVG[id]), a.firstChild); return; }
      var name = NAV_ICON[page] || NAV_ICON[id]; if (name) a.insertBefore(icon(name), a.firstChild);
    });
    // 필터 항목 제목: .filterbar 바로 아래의 글자(상태·지역 등)를 .flabel로 감싼다. 「~」 같은 구분 기호는 제외
    document.querySelectorAll(".filterbar").forEach(function (fb) {
      // 대상: 필터 바로 아래 글자 + 필터 바로 아래 일반 묶음(<span>, 클래스·스타일·라디오 없음) 안의 글자
      var nodes = [].slice.call(fb.childNodes);
      [].slice.call(fb.children).forEach(function (c) { if (c.tagName === "SPAN" && !c.className.replace(/\bon\b/, "").trim() && !c.getAttribute("style") && !c.querySelector(".radio")) nodes = nodes.concat([].slice.call(c.childNodes)); });
      nodes.forEach(function (t) {
        if (t.nodeType !== 3) return;
        var s = t.nodeValue.replace(/\u00a0/g, " ").trim(); if (!s || /^[~·\-–—:]+$/.test(s)) return;
        var sp = document.createElement("span"); sp.className = "flabel"; sp.textContent = s;
        var lead = /^\s/.test(t.nodeValue) ? " " : "", tail = /[\s\u00a0]$/.test(t.nodeValue) ? " " : "";
        var frag = document.createDocumentFragment(); if (lead) frag.appendChild(document.createTextNode(lead)); frag.appendChild(sp); if (tail) frag.appendChild(document.createTextNode(tail));
        t.replaceWith(frag);
      });
    });
    // [새로고침] 버튼(전역): 글자 대신 조금 두꺼운 둥근 화살표 아이콘만. 누르는 동작·상태(비활성 등)는 그대로
    document.querySelectorAll(".wf-btn").forEach(function (b) {
      if (b.textContent.trim() !== "새로고침" || b.classList.contains("btn-refresh")) return;
      b.classList.add("btn-refresh"); b.setAttribute("title", "새로고침"); b.setAttribute("aria-label", "새로고침");
      b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v6h-6"/></svg>';
    });
    // [필터 초기화] 버튼: 왼쪽에 새로고침(둥근 화살표) 아이콘
    document.querySelectorAll(".wf-btn").forEach(function (b) { if (b.textContent.trim() === "필터 초기화" && !b.querySelector("svg, i")) b.insertBefore(icon("rotate-ccw", "lu lu-reset"), b.firstChild); });
    var brand = document.querySelector(".gnb .brand"); if (brand) brand.insertBefore(icon("sprout", "lu brand-lu"), brand.firstChild);
    // 담당자 데스크톱 위 바 시스템명(.dbar .logo) 앞에도 새싹 아이콘
    document.querySelectorAll(".dsk .dbar .logo").forEach(function (n) { if (!n.querySelector(".logo-ic")) n.insertBefore(icon("sprout", "lu logo-ic"), n.firstChild); });
    // 로그인 화면 서비스 이름 앞에도 같은 새싹 아이콘 (글자 크기에 맞춤)
    document.querySelectorAll(".login-brand .lb-name").forEach(function (n) { if (!n.querySelector(".lb-ic")) n.insertBefore(icon("sprout", "lu lb-ic"), n.firstChild); });
    // 사이드바 시스템명을 누르면 홈으로: 직원 역할은 관리자 하나뿐이라 홈은 늘 대시보드(SCR-036) (D-89 — 역할 물류 없앰)
    if (brand) {
      brand.setAttribute("data-go", "SCR-036-대시보드.html"); brand.setAttribute("title", "홈으로"); brand.classList.add("brand-link");
    }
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
    listCounts();
    clearables();
  }

  /* 비워도 되는 날짜 칸(.wf-input.clearable): 입력칸 안 오른쪽에 지우기 X. 값(.val)이 있을 때만 보이고, 누르면 비운다(data-ph = 빈 칸 안내 글자) */
  function clearables() {
    document.querySelectorAll(".wf-input.clearable").forEach(function (el) {
      if (el.parentNode.classList.contains("clear-wrap")) return;
      var w = document.createElement("span"); w.className = "clear-wrap"; el.parentNode.insertBefore(w, el); w.appendChild(el);
      if (el.hasAttribute("data-state")) { w.setAttribute("data-state", el.getAttribute("data-state")); if (el.classList.contains("on")) w.classList.add("on"); el.removeAttribute("data-state"); el.classList.remove("on"); }   // 상태별 보이기는 감싼 칸이 맡는다
      var x = document.createElement("span"); x.className = "clear-x"; x.title = "지우기"; x.setAttribute("aria-label", "지우기");
      x.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M7 7l10 10M17 7L7 17"/></svg>';
      w.appendChild(x);
      var sync = function () { x.style.display = el.classList.contains("val") ? "" : "none"; }; sync();
      x.onclick = function (e) { e.stopPropagation(); e.preventDefault(); el.textContent = el.getAttribute("data-ph") || ""; el.classList.remove("val", "err"); sync(); };
    });
  }

  /* 모든 목록(.pc table.wf) 좌상단에 「총 n건」. n = 보이는 행 수, 또는 data-total(상태별: "176|tab-expired:30")
     data-per가 있으면(페이지 이동 목록) 「총 n건 · 페이지당 m건」. data-count="off"는 제외(요약 표·이미 건수 줄이 있는 목록) */
  function listCounts() {
    var s = location.hash.slice(1);
    document.querySelectorAll(".pc table.wf").forEach(function (t) {
      if (t.getAttribute("data-count") === "off" || t.closest(".modal, .sheet")) return;   // 창 안의 입력 표는 목록이 아님
      var prev = t.previousElementSibling, lc;
      if (prev && prev.classList.contains("list-head")) {   // 목록 머리 줄이 있으면 그 왼쪽 칸에
        var left = prev.querySelector(".lh-left"); lc = left.querySelector(".list-count");
        if (!lc) { lc = document.createElement("span"); lc.className = "list-count"; left.appendChild(lc); }
      } else {
        lc = prev;
        if (!lc || !lc.classList.contains("list-count")) { lc = document.createElement("div"); lc.className = "list-count"; t.parentNode.insertBefore(lc, t); }
      }
      var n = null, tot = t.getAttribute("data-total");
      if (tot) tot.split("|").forEach(function (p) { var kv = p.split(":"); if (kv.length === 1) { if (n === null) n = kv[0]; } else if (kv[0] === s) n = kv[1]; });
      if (tot && t.getAttribute("data-total").indexOf(s + ":") < 0) n = tot.split("|")[0];
      if (n === null) n = [].slice.call(t.querySelectorAll("tr")).filter(function (r) { return r.offsetParent && !r.querySelector("th"); }).length;
      var per = t.getAttribute("data-per");
      lc.innerHTML = "<b>총 " + Number(n).toLocaleString() + "건</b>" + (per ? '<span class="dot">·</span><b>페이지당 ' + per + "건</b>" : "");
      lc.style.display = t.offsetParent ? "" : "none";
    });
  }
  window.addEventListener("hashchange", function () { setTimeout(listCounts, 0); });

  /* ---------- 상품 카드 담기 수량 (design-rules 3-8) ----------
     카드 = .prod[data-price data-stock data-name data-qty-st="상태 상태:수량|…"]. 수량 = 주문서 「배송지를 정하지 않은 상품」 수량(미배정).
     [+] 0→1 이면 주문서에 담김, [−] 1→0 이면 미배정 줄에서 빠짐(배송지 카드 수량은 그대로, POL-051). 남은 수량보다 늘릴 수 없다.
     하단 .cartbar 가 같은 틀(.mob/.dsk) 안의 카드로 「주문서에 n개 상품 · 상품 금액」을 다시 계산한다 */
  var SVG_PLUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>';
  var SVG_MINUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M5 12h14"/></svg>';
  function curState() { return location.hash.slice(1) || (document.querySelector(".pinbar [data-s]") || { getAttribute: function () { return "default"; } }).getAttribute("data-s"); }
  function stVal(spec, s, def) {   // "a b:2|c:5" → 상태 s 의 값
    var out = def; (spec || "").split("|").forEach(function (p) { var i = p.lastIndexOf(":"); if (i < 0) return; if (p.slice(0, i).split(" ").indexOf(s) >= 0) out = +p.slice(i + 1); }); return out;
  }
  function won(n) { return n.toLocaleString("ko-KR") + "원"; }
  function frameOf(el) { return el.closest(".mob, .dsk") || document.body; }
  var QMAX = 9999;   // 수량 입력 범위(0~9,999). 남은 수량은 담기에서 막지 않고 주문 제출 때 검사(POL-014)
  // 소량 남음 칩(design-rules D-18): 남은 수량 1~10이면 사진 왼쪽 위(할인 바가 있으면 그 아래)
  function lowChip(p) {
    var s = +p.getAttribute("data-stock"), ph = p.querySelector(".prod-ph"); if (!ph || ph.querySelector(".low-chip")) return;
    if (s >= 1 && s <= 10) { var c = document.createElement("span"); c.className = "low-chip" + (ph.querySelector(".prod-sale") ? " below-sale" : ""); c.textContent = "소량 남음"; ph.appendChild(c); }
  }
  function renderProd(p) {
    var box = p.querySelector(".qbox"); if (!box) return;
    var q = p._qty || 0, max = QMAX;   // R2 결정: 남은 수량으로 막지 않음(POL-014, 제출 때 검사) — 입력 범위 상한 9,999만
    if (p.hasAttribute("data-pick")) p.classList.toggle("picked", q > 0);   // 상품 고르기(SCR-040): 이 배송지에 1 이상이면 초록 테두리
    if (q <= 0) box.innerHTML = '<span class="q-add" role="button" aria-label="담기">' + SVG_PLUS + '</span>';
    else box.innerHTML = '<span class="q-pill"><span class="q-btn q-minus" role="button" aria-label="빼기">' + SVG_MINUS + '</span><span class="q-n">' + q + '</span><span class="q-btn q-plus' + (q >= max ? ' dis' : '') + '" role="button" aria-label="더하기" title="' + (q >= max ? '9,999까지 담을 수 있습니다' : '') + '">' + SVG_PLUS + '</span></span>';
  }
  function renderBars(frame) {
    frame.querySelectorAll(".cartbar").forEach(function (bar) {
      var n = 0, amt = 0, s = curState();
      frame.querySelectorAll(".prod").forEach(function (p) { var q = p._qty || 0; if (q > 0) { n++; amt += q * +p.getAttribute("data-price"); } });
      n += stVal(bar.getAttribute("data-extra-st"), s, 0);   // 이 화면에 안 보이는 다른 판매(배송지 카드에만 있는 것 등)
      var dests = stVal(bar.getAttribute("data-dests-st"), s, 0), txt = bar.querySelector(".cb-text"), go = bar.querySelector(".cb-go");
      if (n > 0) { txt.innerHTML = '<span class="cb-main">주문서에 ' + n + '개 상품 · <span class="cb-amt">상품 금액 ' + won(amt) + '</span></span><span class="cb-sub">담은 수량 × 적용 단가 · 배송비·선교비는 주문서에서 계산</span>'; go.setAttribute("data-go", go.getAttribute("data-go-cart")); }
      else if (dests > 0) { txt.innerHTML = '<span class="cb-main">주문서에 배송지 ' + dests + '곳</span>'; go.setAttribute("data-go", go.getAttribute("data-go-dests")); }
      else { txt.innerHTML = '<span class="cb-main">주문서 쓰기 — 배송지부터 추가하세요</span>'; go.setAttribute("data-go", go.getAttribute("data-go-empty")); }
    });
  }
  function initProds() {
    var s = curState();
    document.querySelectorAll(".prod").forEach(function (p) { p._qty = stVal(p.getAttribute("data-qty-st"), s, 0); renderProd(p); lowChip(p); });
    document.querySelectorAll(".mob, .dsk").forEach(renderBars);
  }
  function tip(box, msg) { var t = document.createElement("span"); t.className = "q-tip"; t.textContent = msg; box.appendChild(t); setTimeout(function () { t.remove(); }, 1600); }
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".qbox .q-add, .qbox .q-btn"); if (!b) return;
    e.preventDefault(); e.stopPropagation();   // 카드 이동(상세)으로 보지 않는다
    var p = b.closest(".prod"), box = p.querySelector(".qbox"), q = p._qty || 0, max = QMAX, frame = frameOf(p);
    if (b.classList.contains("q-minus")) q = Math.max(0, q - 1);
    else {
      if (q >= max) { tip(box, "9,999" + (p.getAttribute("data-unit") || "") + "까지 담을 수 있습니다"); return; }
      if (q === 0 && curState() === "err-limit") { tip(box, "주문서에 20종이 있어 더 담을 수 없습니다"); return; }   // 21종째(POL-017)
      q++;
    }
    p._qty = q; renderProd(p); renderBars(frame);
    box.classList.remove("bump"); void box.offsetWidth; box.classList.add("bump");
    frame.querySelectorAll(".cartbar").forEach(function (bar) { bar.classList.remove("bump"); void bar.offsetWidth; bar.classList.add("bump"); });
  }, true);
  window.addEventListener("hashchange", function () { setTimeout(initProds, 0); });

  /* ---------- 품절 요약 카드 [−] (design-rules D-17): 넣은 수량만 줄인다. 0이 되면 수량 줄을 없앤다 ---------- */
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".sob-minus"); if (!b) return; e.preventDefault(); e.stopPropagation();
    var q = b.closest(".sob-qty"), n = q.querySelector(".sob-n"), v = (+n.textContent || 0) - 1;
    if (v <= 0) q.remove(); else n.textContent = v;
  });

  /* ---------- 배송비 정책 카드 [더 보기] (design-rules D-20): 모바일에서 반만 보이다가 펼침/접기 ---------- */
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".fee-more, .fold-more"); if (!b) return; e.preventDefault(); e.stopPropagation();
    var c = b.closest(".fee-card, .fold"), open = c.classList.toggle("open");
    b.textContent = open ? "접기" : "더 보기"; b.setAttribute("aria-expanded", open ? "true" : "false");
  });

  /* ---------- 비밀번호 보기 (design-rules D-15): 입력칸 안 눈 아이콘. 누르면 보기 ↔ 숨기기 ---------- */
  var EYE_ON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>';
  var EYE_OFF = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49"/><path d="M14.084 14.158a3 3 0 0 1-4.242-4.242"/><path d="M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143"/><path d="m2 2 20 20"/></svg>';
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".pw-eye"); if (!b) return; e.preventDefault(); e.stopPropagation();
    var f = b.closest(".pw-field"), shown = f.classList.toggle("shown");
    b.innerHTML = shown ? EYE_OFF : EYE_ON; b.setAttribute("aria-label", shown ? "비밀번호 숨기기" : "비밀번호 보기"); b.title = b.getAttribute("aria-label");
    f.querySelectorAll(".wf-input.val").forEach(function (i) {   // 목업: 가린 값(●●●)을 예시 글자로 바꿔 보여 줌
      if (shown) { i.dataset.mask = i.textContent; i.textContent = "wild1234"; } else if (i.dataset.mask) i.textContent = i.dataset.mask;
    });
  });
  document.addEventListener("DOMContentLoaded", initProds);

  /* 배송지 카드 「배송품목」 아코디언 (design-rules D-6): 기본 펼침. 제목 줄을 누르면 접힘/펼침, 꺾쇠는 펼침 ⌃ / 접힘 ⌄ */
  var SVG_CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 15 6-6 6 6"/></svg>';
  function initAccordions() {
    document.querySelectorAll(".dcard > .dc-sec").forEach(function (t) {
      if (t.classList.contains("dc-toggle")) return;
      var card = t.parentNode, n = card.querySelectorAll(".dc-item").length;
      t.classList.add("dc-toggle"); t.setAttribute("role", "button"); t.setAttribute("aria-expanded", "true");
      t.innerHTML = t.textContent.trim() + (n ? ' <span class="dc-cnt">' + n + '개</span>' : '') + '<span class="dc-chev">' + SVG_CHEV + '</span>';
      t.addEventListener("click", function () { var closed = card.classList.toggle("dc-closed"); t.setAttribute("aria-expanded", closed ? "false" : "true"); });
    });
  }
  document.addEventListener("DOMContentLoaded", initAccordions);

  /* 관리자 사이드바 구획 접기·펼치기 (D-81, 03-ia.md 4장 · design-rules 6장)
     - 구획 이름(.side-label)을 누르면 그 아래 메뉴 묶음이 접히고 펼쳐진다. 구획마다 따로(여러 개 동시 펼침 가능)
     - 기본은 모두 펼침. 접은 구획은 브라우저 저장소에 기억(제안값). 지금 화면(.on)이 든 구획은 늘 펼침
     - 키보드: Tab으로 구획 이름에 가고 Enter·Space로 토글. aria-expanded 표시 */
  var NAV_KEY = "wo.adminNav.collapsed";
  function readCollapsed() { try { return JSON.parse(localStorage.getItem(NAV_KEY) || "[]"); } catch (e) { return []; } }
  function writeCollapsed(a) { try { localStorage.setItem(NAV_KEY, JSON.stringify(a)); } catch (e) {} }
  function initSideGroups() {
    document.querySelectorAll(".gnb").forEach(function (gnb) {
      if (gnb.querySelector(".side-group")) return;
      var collapsed = readCollapsed();
      [].slice.call(gnb.querySelectorAll(":scope > .side-label")).forEach(function (label) {
        var name = label.textContent.trim(), grp = document.createElement("div");
        grp.className = "side-group";
        var el = label.nextElementSibling;
        while (el && !el.classList.contains("side-label") && !el.classList.contains("spacer") && el.tagName === "A") {
          var next = el.nextElementSibling; grp.appendChild(el); el = next;
        }
        label.parentNode.insertBefore(grp, label.nextSibling);
        var hasCur = !!grp.querySelector("a.on");
        var closed = !hasCur && collapsed.indexOf(name) >= 0;
        label.classList.add("side-toggle"); label.setAttribute("role", "button"); label.setAttribute("tabindex", "0");
        label.innerHTML = '<span>' + name + '</span><span class="side-chev">' + SVG_CHEV + '</span>';
        function apply() { grp.classList.toggle("collapsed", closed); label.classList.toggle("collapsed", closed); label.setAttribute("aria-expanded", closed ? "false" : "true"); }
        function toggle() {
          closed = !closed; apply();
          var a = readCollapsed().filter(function (x) { return x !== name; }); if (closed) a.push(name); writeCollapsed(a);
        }
        label.addEventListener("click", toggle);
        label.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); } });
        apply();
      });
    });
  }
  document.addEventListener("DOMContentLoaded", initSideGroups);

  /* 목록 행 선택 + 「작업」 메뉴 (D-82, design-rules 4-7)
     표기: <table class="wf pick" id="T">의 행 <tr data-acts="사용 중지|역할 변경">에 첫 칸 <td class="sel"><span class="radio"></span></td>
           목록 머리 줄: <span class="act-menu" data-for="T"><span class="wf-btn act-btn">작업</span>
                         <span class="act-list"><span class="act-item" data-act="사용 중지" data-go="#…">사용 중지</span>…</span></span>
     - 링크·버튼이 아닌 곳을 누르면 그 행 선택(한 줄만). 선택 전 [작업]은 비활성
     - 메뉴 항목 중 고른 행의 data-acts에 없는 것은 흐리게(누를 수 없음). 항목을 누르면 원래 버튼과 같은 data-go */
  var SVG_DOWN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>';
  function pickMenuOf(table) { return table.id ? document.querySelector('.act-menu[data-for="' + table.id + '"]') : null; }
  function syncMenu(menu, row) {
    if (!menu) return;
    var btn = menu.querySelector(".act-btn"), acts = row ? (row.getAttribute("data-acts") || "").split("|") : [];
    btn.classList.toggle("dis", !row); btn.setAttribute("aria-disabled", row ? "false" : "true");
    btn.title = row ? "" : "목록에서 한 줄을 고르세요";
    menu.querySelectorAll(".act-item").forEach(function (it) {
      var ok = !!row && acts.indexOf(it.getAttribute("data-act")) >= 0;
      it.classList.toggle("dis", !ok); it.setAttribute("aria-disabled", ok ? "false" : "true");
    });
  }
  function closeMenus(except) { document.querySelectorAll(".act-menu.open").forEach(function (m) { if (m !== except) m.classList.remove("open"); }); }
  function initPickTables() {
    document.querySelectorAll(".act-menu .act-btn").forEach(function (b) {
      if (!b.querySelector(".act-caret")) { var s = document.createElement("span"); s.className = "act-caret"; s.innerHTML = SVG_DOWN; b.appendChild(s); }
      b.setAttribute("role", "button"); b.setAttribute("aria-haspopup", "menu"); b.setAttribute("tabindex", "0");
    });
    document.querySelectorAll(".act-menu .act-list").forEach(function (l) { l.setAttribute("role", "menu"); });
    document.querySelectorAll("table.pick").forEach(function (tb) {
      var pre = tb.querySelector("tr.sel-on"); syncMenu(pickMenuOf(tb), pre);
      tb.addEventListener("click", function (e) {
        if (e.target.closest("a, [data-go], .wf-btn, input, select, textarea")) return;
        var tr = e.target.closest("tr"); if (!tr || !tr.querySelector("td.sel")) return;
        tb.querySelectorAll("tr.sel-on").forEach(function (r) { r.classList.remove("sel-on"); var x = r.querySelector("td.sel .radio"); if (x) x.classList.remove("on"); });
        tr.classList.add("sel-on"); var rd = tr.querySelector("td.sel .radio"); if (rd) rd.classList.add("on");
        syncMenu(pickMenuOf(tb), tr);
      });
    });
    // 비활성 항목·버튼은 data-go 처리(_wf.js)보다 먼저 막는다(캡처 단계)
    document.addEventListener("click", function (e) {
      var dis = e.target.closest(".act-item.dis, .act-btn.dis");
      if (dis) { e.stopPropagation(); e.preventDefault(); return; }
      var btn = e.target.closest(".act-btn");
      if (btn) { var m = btn.closest(".act-menu"); closeMenus(m); m.classList.toggle("open"); e.stopPropagation(); return; }
      if (e.target.closest(".act-item")) { closeMenus(null); return; }
      if (!e.target.closest(".act-menu")) closeMenus(null);
    }, true);
    document.querySelectorAll(".act-menu .act-item").forEach(function (it) { it.setAttribute("role", "menuitem"); it.setAttribute("tabindex", "-1"); });
    function items(m) { return [].slice.call(m.querySelectorAll(".act-item:not(.dis)")); }
    document.addEventListener("keydown", function (e) {
      var inList = e.target.closest && e.target.closest(".act-list"), m = e.target.closest && e.target.closest(".act-menu");
      if (e.key === "Escape" && m) { m.classList.remove("open"); m.querySelector(".act-btn").focus(); return; }
      if (e.key === "Escape") { closeMenus(null); return; }
      var b = e.target.closest && e.target.closest(".act-btn");
      if (b && (e.key === "Enter" || e.key === " ")) {
        e.preventDefault(); if (b.classList.contains("dis")) return;
        b.click(); var f = items(b.closest(".act-menu"))[0]; if (f) f.focus(); return;
      }
      if (inList && (e.key === "ArrowDown" || e.key === "ArrowUp")) {
        e.preventDefault(); var a = items(m), i = a.indexOf(document.activeElement);
        i = e.key === "ArrowDown" ? (i + 1) % a.length : (i - 1 + a.length) % a.length; if (a[i]) a[i].focus(); return;
      }
      if (inList && e.key === "Enter" && e.target.classList.contains("act-item")) { e.preventDefault(); e.target.click(); }
    });
  }
  document.addEventListener("DOMContentLoaded", initPickTables);

  var s = document.createElement("script");
  s.src = "https://cdn.jsdelivr.net/npm/lucide@0.469.0/dist/umd/lucide.min.js";
  s.onload = function () { if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", decorate); else decorate(); };
  document.head.appendChild(s);
})();
