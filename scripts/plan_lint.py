#!/usr/bin/env python3
"""PlanLoop 기획 산출물 기계 검사기.

CLAUDE.md의 완료 정의(DoD)·정합성 규칙 중 기계적으로 판정할 수 있는 것을 검사한다.
/plan-status 가 먼저 이 스크립트를 실행하고, 판단이 필요한 항목만 사람이·Claude가 본다.

사용법:
    python scripts/plan_lint.py projects/<프로젝트>      # 한 프로젝트
    python scripts/plan_lint.py --all                    # projects/ 아래 전부
    python scripts/plan_lint.py projects/a --brief       # 요약 표만

결과 기호: ❌ 문제(DoD 위반) · ⚠️ 경고(사람 확인) · ✅ 통과 · ⏭ 건너뜀(사유 표시)
종료 코드: ❌ 가 하나라도 있으면 1, 아니면 0.

규칙: 실행하지 못한 검사는 ✅ 로 보고하지 않는다. 반드시 ⏭ 와 사유를 남긴다.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent

FAIL, WARN, PASS, SKIP = "❌", "⚠️", "✅", "⏭"
ORDER = {FAIL: 0, WARN: 1, SKIP: 2, PASS: 3}

ID_RE = re.compile(r"\b(REQ|NFR|POL|SCR|TC)-(\d{2,})\b")
FIRST_CELL_RE = re.compile(r"^\|\s*[~*\s]*((?:REQ|NFR|POL|SCR|TC)-\d{2,})\b")
HEADING_ID_RE = re.compile(r"^#{2,5}\s*[~*\s]*((?:REQ|NFR|POL|SCR|TC)-\d{2,})\b")
CHECKBOX_RE = re.compile(r"^\s*[-*]\s*\[[ xX]\]")
VERSION_RE = re.compile(r"v(\d+)\.(\d+)")
DOC_VERSION_RE = re.compile(r"^\|\s*문서 버전\s*\|\s*(v\d+\.\d+)")
RULES_ROW_RE = re.compile(r"^\|\s*작성 규칙\s*\|.*RFC\s*2119")

KEYWORDS = {"MUST NOT": "**절대**", "MUST": "**반드시**", "SHOULD": "**권장**", "MAY": "**할 수 있다**"}
KEYWORD_ANY_RE = re.compile(r"\*\*(반드시|절대|권장|할 수 있다)\*\*")
DESC_MARK_RE = re.compile(r"<!--\s*설명\b[^>]*-->")  # 범위를 알려 주는 부정문 — 요구가 아니라 설명 (예: D-141)
VAGUE_WORDS = ["빠르게", "신속하게", "깔끔하게", "적절히", "적절한", "원활하게", "원활한", "충분히", "편리하게", "직관적"]

MAX_EXAMPLES = 8

# 상태 4종 — 화면마다 이름이 다르게 적힌 경우(예: 「제출 중」)를 같은 상태로 본다
STATE_ALIASES = [
    ("기본", ["기본"]),
    ("로딩", ["로딩", "조회 중", "불러오는 중", "처리 중", "제출 중", "저장 중", "스켈레톤", "스피너"]),
    ("빈", ["빈", "0건", "데이터 없음"]),
    ("에러", ["에러", "오류", "실패"]),
]


@dataclass
class Doc:
    path: Path
    lines: list[str]

    @property
    def text(self) -> str:
        return "\n".join(self.lines)

    @property
    def rules_applied(self) -> bool:
        return any(RULES_ROW_RE.match(l) for l in self.lines[:25])


@dataclass
class Result:
    name: str
    status: str
    summary: str
    details: list[str] = field(default_factory=list)


def load(path: Path) -> Doc | None:
    if not path.is_file():
        return None
    return Doc(path, path.read_text(encoding="utf-8", errors="replace").splitlines())


def rel(doc: Doc, lineno: int) -> str:
    try:
        p = doc.path.relative_to(ROOT)
    except ValueError:
        p = doc.path
    return f"{p.as_posix()}:{lineno}"


def sections(doc: Doc, prefix: str) -> list[tuple[str, int, list[str]]]:
    """'### PREFIX-###' 제목으로 시작하는 절을 (ID, 시작 줄, 줄 목록)으로 나눈다."""
    out: list[tuple[str, int, list[str]]] = []
    cur: tuple[str, int, list[str]] | None = None
    level = 0
    for i, line in enumerate(doc.lines, 1):
        m = HEADING_ID_RE.match(line)
        if m and m.group(1).startswith(prefix + "-"):
            if cur:
                out.append(cur)
            level = len(line) - len(line.lstrip("#"))
            cur = (m.group(1), i, [line])
            continue
        if cur:
            h = re.match(r"^(#{1,6})\s", line)
            if h and len(h.group(1)) <= level:
                out.append(cur)
                cur = None
            else:
                cur[2].append(line)
    if cur:
        out.append(cur)
    return out


def is_retired(lines: list[str]) -> bool:
    head = lines[0]
    return "~~" in head or "폐기" in head or "결번" in head


def section_by_heading(doc: Doc, keyword: str) -> list[str]:
    """제목에 keyword가 든 첫 절의 본문 줄."""
    out: list[str] = []
    level = None
    for line in doc.lines:
        h = re.match(r"^(#{1,6})\s+(.*)", line)
        if level is None:
            if h and keyword in h.group(2):
                level = len(h.group(1))
            continue
        if h and len(h.group(1)) <= level:
            break
        out.append(line)
    return out


def table_rows(lines: list[str], *must_have: str) -> tuple[list[str], list[list[str]]]:
    """헤더에 must_have 열 이름이 모두 든 첫 표의 (헤더, 행들). 열 이름은 부분 일치."""
    header: list[str] = []
    rows: list[list[str]] = []
    in_table = False
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            if in_table:
                break
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if not in_table:
            if all(any(m in c for c in cells) for m in must_have):
                header, in_table = cells, True
            continue
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return header, rows


def col(header: list[str], name: str) -> int | None:
    for i, h in enumerate(header):
        if name in h:
            return i
    return None


def glossary_lines(doc: Doc) -> list[str]:
    """「용어」 절, 없으면 첫 칸이 「용어」인 표(예: 「읽는 법」 안의 용어 표)."""
    sec = section_by_heading(doc, "용어")
    if sec:
        return sec
    out, on = [], False
    for line in doc.lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.strip().startswith("|") else None
        if not on and cells and cells[0] == "용어":
            on = True
        if on:
            if cells is None:
                break
            out.append(line)
    return out


class Project:
    def __init__(self, path: Path):
        self.path = path
        self.name = path.name
        self.brief = load(path / "00-brief.md")
        self.prd = load(path / "01-prd.md")
        self.pol = load(path / "02-policy.md")
        self.ia = load(path / "03-ia.md")
        self.tc = load(path / "05-qa-tc.md")
        sdir = self._screen_dir_from_ia(path)
        self.screen_dir = sdir if sdir.is_dir() else None
        self.screen_mds = sorted(sdir.glob("SCR-*.md")) if self.screen_dir else []
        self.screen_htmls = sorted(sdir.glob("SCR-*.html")) if self.screen_dir else []
        self.screens = [d for d in (load(p) for p in self.screen_mds) if d]
        self.main_docs = [d for d in (self.brief, self.prd, self.pol, self.ia, self.tc) if d] + self.screens

    def _screen_dir_from_ia(self, path: Path) -> Path:
        """화면정의서 폴더: 03-ia.md 화면 목록 링크가 가장 많이 가리키는 `04-screens*/` (예: 04-screens-v2). 없으면 04-screens."""
        counts: dict[str, int] = {}
        if self.ia:
            for line in self.ia.lines:
                for m in re.finditer(r"\((04-screens[^/)\s]*)/SCR-", line):
                    counts[m.group(1)] = counts.get(m.group(1), 0) + 1
        for name in sorted(counts, key=counts.get, reverse=True):
            if (path / name).is_dir():
                return path / name
        return path / "04-screens"

    # ---------- ID 정의 ----------
    def defined(self) -> dict[str, set[str]]:
        defs: dict[str, set[str]] = {k: set() for k in ("REQ", "NFR", "POL", "SCR", "TC")}
        where = {"REQ": [self.prd], "NFR": [self.prd], "POL": [self.pol], "SCR": [self.ia], "TC": [self.tc]}
        for prefix, docs in where.items():
            for d in docs:
                if not d:
                    continue
                for line in d.lines:
                    for rx in (FIRST_CELL_RE, HEADING_ID_RE):
                        m = rx.match(line)
                        if m and m.group(1).startswith(prefix + "-"):
                            defs[prefix].add(m.group(1))
        for p in self.screen_mds + self.screen_htmls:
            m = re.match(r"(SCR-\d+)", p.name)
            if m:
                defs["SCR"].add(m.group(1))
        return defs

    def has_definer(self, prefix: str) -> bool:
        return {"REQ": self.prd, "NFR": self.prd, "POL": self.pol, "SCR": self.ia or self.screen_dir, "TC": self.tc}[prefix] is not None


# ======================================================================
# 검사
# ======================================================================

def check_refs(p: Project) -> list[Result]:
    defs = p.defined()
    broken: dict[str, list[str]] = {}
    skipped = sorted({k for k in defs if not p.has_definer(k)})
    for d in p.main_docs:
        for i, line in enumerate(d.lines, 1):
            for m in ID_RE.finditer(line):
                pid = f"{m.group(1)}-{m.group(2)}"
                if m.group(1) in skipped:
                    continue
                if pid not in defs[m.group(1)]:
                    broken.setdefault(pid, []).append(rel(d, i))
    res = []
    if broken:
        det = [f"`{k}` — {v[0]}" + (f" 외 {len(v) - 1}곳" if len(v) > 1 else "") for k, v in sorted(broken.items())]
        res.append(Result("깨진 ID 참조", FAIL, f"정의되지 않은 ID {len(broken)}개", det))
    else:
        res.append(Result("깨진 ID 참조", PASS, "모든 참조가 정의된 ID"))
    if skipped:
        res[-1].summary += f" (정의 문서 없어 {', '.join(skipped)} 제외)"

    # 고아 REQ: PRD 밖 어디에서도 참조되지 않는 REQ
    if p.prd and defs["REQ"]:
        others = "\n".join(d.text for d in p.main_docs if d is not p.prd)
        orphans = sorted(r for r in defs["REQ"] if not re.search(rf"\b{r}\b", others))
        retired = {sid for sid, _, ls in sections(p.prd, "REQ") if is_retired(ls)}
        orphans = [o for o in orphans if o not in retired]
        if orphans:
            res.append(Result("고아 REQ", WARN, f"다른 문서에서 참조되지 않는 REQ {len(orphans)}개", [", ".join(orphans)]))
        else:
            res.append(Result("고아 REQ", PASS, "모든 REQ가 다른 문서에서 참조됨"))

    # 결정 ID(D-##): 산출물이 인용한 D 번호가 minutes/ 결정 표에 있는가
    mdir = p.path / "minutes"
    defined_d: set[int] = set()
    for f in sorted(mdir.glob("*.md")) if mdir.is_dir() else []:
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"^\|\s*[~*\s]*D-(\d+)\b", line)
            if m:
                defined_d.add(int(m.group(1)))
    if not defined_d:
        res.append(Result("결정 ID(D) 참조", SKIP, "minutes/ 에 D-## 결정 표 없음"))
    else:
        miss: dict[str, str] = {}
        for d in p.main_docs:
            in_schedule = False  # 마일스톤의 「D-30」은 날짜 계산이지 결정 ID가 아니다
            for i, line in enumerate(d.lines, 1):
                h = re.match(r"^#{1,6}\s+(.*)", line)
                if h:
                    in_schedule = any(k in h.group(1) for k in ("마일스톤", "일정"))
                if in_schedule:
                    continue
                for m in re.finditer(r"(?<![\w-])D-(\d+)\b", line):
                    if int(m.group(1)) not in defined_d:
                        miss.setdefault(f"D-{m.group(1)}", rel(d, i))
        res.append(Result("결정 ID(D) 참조", WARN if miss else PASS,
                          f"회의록 결정 표에 없는 D 번호 {len(miss)}개" if miss else f"인용된 D 번호 모두 회의록에 있음 (정의 {len(defined_d)}개)",
                          [f"`{k}` — {v}" for k, v in sorted(miss.items())]))
    return res


def check_prd(p: Project) -> list[Result]:
    if not p.prd:
        return [Result("PRD 검사", SKIP, "01-prd.md 없음")]
    res = []
    # 인수 조건 2개 이상
    bad = []
    secs = sections(p.prd, "REQ")
    for sid, ln, lines in secs:
        if is_retired(lines):
            continue
        n = sum(1 for l in lines if CHECKBOX_RE.match(l))
        if n < 2:
            bad.append(f"`{sid}` 인수 조건 {n}개 — {rel(p.prd, ln)}")
    if not secs:
        res.append(Result("REQ 인수 조건 ≥2", SKIP, "`### REQ-###` 절을 찾지 못함"))
    else:
        res.append(Result("REQ 인수 조건 ≥2", FAIL if bad else PASS,
                          f"{len(bad)}개 REQ 미달" if bad else f"REQ {len(secs)}개 모두 충족", bad))

    # P0 REQ의 POL·SCR 연결
    header, rows = table_rows(p.prd.lines, "ID", "우선", "관련 정책")
    ci_id, ci_pri, ci_pol, ci_scr = (col(header, n) for n in ("ID", "우선", "관련 정책", "관련 화면"))
    if None in (ci_id, ci_pri, ci_pol, ci_scr):
        res.append(Result("P0 REQ 연결", SKIP, "REQ 목록 표(ID/우선순위/관련 정책/관련 화면 열)를 찾지 못함"))
    else:
        bad = []
        ok_none = re.compile(r"해당 없음|없음|불필요|N/?A|^-$")
        phases = [(ci_pol, "POL")] if p.pol else []
        if p.ia or p.screens:
            phases.append((ci_scr, "SCR"))
        for r in rows:
            if len(r) <= max(ci_id, ci_pri, ci_pol, ci_scr) or "P0" not in r[ci_pri] or "~~" in r[ci_id]:
                continue
            for ci, pre in phases:
                cell = r[ci]
                if not re.search(rf"{pre}-\d+", cell) and not ok_none.search(cell):
                    bad.append(f"`{r[ci_id]}` {pre} 미연결 (값: `{cell or '빈칸'}`)")
        scope = "·".join(x for _, x in phases) or "없음"
        note = "" if len(phases) == 2 else f" (정책서·IA가 아직 없어 {scope}만 검사)"
        res.append(Result("P0 REQ 연결", FAIL if bad else PASS, (f"{len(bad)}건 미연결" if bad else f"P0 REQ 모두 {scope} 연결") + note, bad))

    # 리스크
    risk = section_by_heading(p.prd, "리스크")
    _, rrows = table_rows(risk, "리스크")
    filled = [r for r in rrows if len(r) > 1 and r[1] and not set(r[1]) <= {" ", "-"}]
    if not risk:
        res.append(Result("리스크 기재", FAIL, "「리스크」 절 없음"))
    else:
        res.append(Result("리스크 기재", PASS if filled else FAIL, f"리스크 {len(filled)}건"))

    # 용어 표
    glossary = glossary_lines(p.prd)
    if glossary:
        res.append(Result("용어 표", PASS, "용어 표 있음"))
    else:
        res.append(Result("용어 표", FAIL if p.prd.rules_applied else WARN,
                          "「용어」 절 없음" + ("" if p.prd.rules_applied else " (작성 규칙 미적용 문서 — 권장)")))
    return res


def check_policy(p: Project) -> list[Result]:
    if not p.pol:
        return [Result("정책서 검사", SKIP, "02-policy.md 없음")]
    res = []
    secs = [s for s in sections(p.pol, "POL") if not is_retired(s[2])]
    if not secs:
        return [Result("POL 6요소", SKIP, "`### POL-###` 절을 찾지 못함")]
    need = [("규칙", r"\*\*규칙"), ("적용 시점", r"\*\*적용 시점"), ("위반 처리", r"\*\*위반"),
            ("예외", r"\*\*예외"), ("의사코드", r"```")]
    if p.tc:
        need.append(("TC", r"\bTC-\d+"))
    bad = []
    for sid, ln, lines in secs:
        body = "\n".join(lines)
        miss = [n for n, rx in need if not re.search(rx, body)]
        if miss:
            bad.append(f"`{sid}` 없음: {', '.join(miss)} — {rel(p.pol, ln)}")
    note = "" if p.tc else " (05-qa-tc.md가 아직 없어 TC 요소는 제외 — 5요소 검사)"
    res.append(Result("POL 6요소", FAIL if bad else PASS,
                      (f"{len(bad)}/{len(secs)}개 POL 누락" if bad else f"POL {len(secs)}개 모두 충족") + note, bad))

    # 수준 키워드 (작성 규칙 적용 문서만)
    if not p.pol.rules_applied:
        res.append(Result("POL 수준 키워드", SKIP, "작성 규칙(RFC 2119) 행이 없는 문서 — 기존 문서는 CR 때 적용"))
    else:
        header, rows = table_rows(p.pol.lines, "ID", "수준")
        ci_id, ci_lv = col(header, "ID"), col(header, "수준")
        levels = {r[ci_id].strip("~* "): r[ci_lv] for r in rows if ci_id is not None and ci_lv is not None and len(r) > max(ci_id, ci_lv)}
        bad = []
        for sid, ln, lines in secs:
            rule = next((l for l in lines if "**규칙" in l), "")
            if not KEYWORD_ANY_RE.search(rule):
                bad.append(f"`{sid}` 규칙 문장에 굵은 수준 키워드 없음 — {rel(p.pol, ln)}")
                continue
            lv = levels.get(sid, "").upper().strip()
            if not lv:
                bad.append(f"`{sid}` 정책 목록 「수준」 열 비어 있음")
            elif lv in KEYWORDS and KEYWORDS[lv] not in rule:
                bad.append(f"`{sid}` 「수준」 열 {lv} ↔ 규칙 문장 키워드 불일치")
        res.append(Result("POL 수준 키워드", FAIL if bad else PASS, f"{len(bad)}건" if bad else "모든 POL 규칙에 키워드·수준 일치", bad))
    return res


def check_screens(p: Project) -> list[Result]:
    if not p.screen_dir:
        return [Result("화면 검사", SKIP, "화면정의서 폴더(04-screens/) 없음")]
    res = []
    md_stems = {x.stem for x in p.screen_mds}
    # SCR-002-이름.mobile.html 같은 변형 목업은 기본 화면(SCR-002-이름)에 속한다
    html_stems = {x.name.split(".")[0] for x in p.screen_htmls}
    unpaired = sorted(f"{s}.md 만 있음" for s in md_stems - html_stems) + sorted(f"{s}.html 만 있음" for s in html_stems - md_stems)
    if not md_stems and not html_stems:
        return [Result("화면 검사", SKIP, "SCR-*.md/.html 없음")]
    res.append(Result(".md/.html 쌍", FAIL if unpaired else PASS, f"{len(unpaired)}건" if unpaired else f"화면 {len(md_stems)}개 쌍 일치", unpaired))

    idx = p.screen_dir / "index.html"
    if not idx.is_file():
        res.append(Result("index.html 등재", FAIL, f"{p.screen_dir.name}/index.html 없음"))
    else:
        itext = idx.read_text(encoding="utf-8", errors="replace")
        missing = sorted(s for s in md_stems | html_stems if s.split("-", 2)[0] + "-" + s.split("-", 2)[1] not in itext)
        res.append(Result("index.html 등재", FAIL if missing else PASS, f"{len(missing)}개 누락" if missing else "모든 화면 등재", missing))

    # [n] 일치 · 상태 4종
    n_bad, st_bad, st_missing = [], [], []
    badge = re.compile(r'class="n(?:\s[^"]*)?"[^>]*>\s*([0-9]+[a-z]?(?:-[0-9]+)?)\s*<')
    for d in p.screens:
        comp = section_by_heading(d, "구성 요소")
        md_nums = {m.group(1) for l in comp for m in [re.match(r"^\|\s*\[?([0-9]+[a-z]?(?:-[0-9]+)?)\]?\s*\|", l)] if m}
        h = d.path.with_suffix(".html")
        if h.is_file() and md_nums:
            html_nums = set(badge.findall(h.read_text(encoding="utf-8", errors="replace")))
            only_md, only_html = sorted(md_nums - html_nums), sorted(html_nums - md_nums)
            if only_md or only_html:
                n_bad.append(f"{d.path.stem}: .md에만 {only_md or '-'} / .html에만 {only_html or '-'}")
        state = section_by_heading(d, "상태별 화면") or section_by_heading(d, "상태")
        st_text = "\n".join(state)
        miss = [k for k, alts in STATE_ALIASES if not any(a in st_text for a in alts)]
        if not state:
            st_missing.append(f"{d.path.stem}: 「상태별 화면」 절 없음")
        elif miss:
            st_bad.append(f"{d.path.stem}: {', '.join(miss)} 없음")
    res.append(Result("구성요소 번호 [n]", WARN if n_bad else PASS,
                      f"{len(n_bad)}개 화면 불일치 (목업이 JS로 배지를 그리면 오탐 — 눈으로 확인)" if n_bad else "모든 화면 일치", n_bad))
    res.append(Result("상태 절", FAIL if st_missing else PASS, f"{len(st_missing)}개 화면에 없음" if st_missing else "모든 화면에 있음", st_missing))
    res.append(Result("상태 4종", WARN if st_bad else PASS,
                      f"{len(st_bad)}개 화면에서 상태 이름을 못 찾음 — 해당 없으면 「해당 없음」 행을 적는다" if st_bad else "모든 화면 4종 정의", st_bad))
    return res


def check_tc(p: Project) -> list[Result]:
    if not p.tc:
        return [Result("TC 커버리지", SKIP, "05-qa-tc.md 없음")]
    res = []
    tct = p.tc.text
    if p.prd:
        header, rows = table_rows(p.prd.lines, "ID", "우선", "관련 정책")
        ci_id, ci_pri = col(header, "ID"), col(header, "우선")
        if ci_id is None or ci_pri is None:
            res.append(Result("P0 REQ → TC", SKIP, "REQ 목록 표를 찾지 못함"))
        else:
            p0 = [r[ci_id].strip("~* ") for r in rows if len(r) > max(ci_id, ci_pri) and "P0" in r[ci_pri] and "~~" not in r[ci_id]]
            miss = [r for r in p0 if not re.search(rf"\b{r}\b", tct)]
            res.append(Result("P0 REQ → TC", FAIL if miss else PASS, f"TC 없는 P0 REQ {len(miss)}개" if miss else f"P0 REQ {len(p0)}개 모두 TC 있음", [", ".join(miss)] if miss else []))
    else:
        res.append(Result("P0 REQ → TC", SKIP, "01-prd.md 없음"))

    if p.pol:
        pols = [sid for sid, _, ls in sections(p.pol, "POL") if not is_retired(ls)]
        header, rows = table_rows(p.tc.lines, "ID", "유형")
        ci_type = col(header, "유형")
        neg_refs, any_refs = set(), set()
        for r in rows:
            refs = {f"POL-{m}" for m in re.findall(r"POL-(\d+)", " ".join(r))}
            any_refs |= refs
            if ci_type is not None and len(r) > ci_type and "정상" not in r[ci_type]:
                neg_refs |= refs
        miss = [x for x in pols if not re.search(rf"\b{x}\b", tct)]
        only_pos = [x for x in pols if x not in miss and ci_type is not None and x in any_refs and x not in neg_refs]
        res.append(Result("POL → TC", FAIL if miss else PASS, f"TC 없는 POL {len(miss)}개" if miss else f"POL {len(pols)}개 모두 TC 있음", [", ".join(miss)] if miss else []))
        if only_pos:
            res.append(Result("POL 위반 케이스 TC", WARN, f"목록 표에서 「정상」 유형 TC에만 연결된 POL {len(only_pos)}개 — 위반 케이스 확인", [", ".join(only_pos)]))
    else:
        res.append(Result("POL → TC", SKIP, "02-policy.md 없음"))
    return res


def check_versions(p: Project) -> list[Result]:
    bad, checked = [], 0
    for d in p.main_docs:
        head = next((m.group(1) for l in d.lines[:30] for m in [DOC_VERSION_RE.match(l)] if m), None)
        hist = section_by_heading(d, "변경 이력") or section_by_heading(d, "변경이력")
        vers = [tuple(map(int, m.groups())) for l in hist for m in [re.match(r"^\|\s*v(\d+)\.(\d+)", l.strip())] if m]
        if not head or not vers:
            continue
        checked += 1
        hv = tuple(map(int, VERSION_RE.match(head).groups()))
        if hv != max(vers):
            bad.append(f"{d.path.name}: 문서정보 {head} ↔ 변경이력 최고 v{max(vers)[0]}.{max(vers)[1]}")
    if not checked:
        return [Result("버전 일치", SKIP, "문서정보 버전과 변경이력을 함께 가진 문서 없음")]
    return [Result("버전 일치", WARN if bad else PASS, f"{len(bad)}건 불일치" if bad else f"문서 {checked}개 일치", bad)]


def check_language(p: Project) -> list[Result]:
    res = []
    req_docs = [d for d in (p.prd, p.pol) if d] + p.screens
    if not req_docs:
        return [Result("문장 검사", SKIP, "PRD·정책서·화면정의서 없음")]

    def scan(docs, rx, skip_hist=True):
        """변경 이력·읽는 법·용어 절(규칙을 설명하는 곳)은 빼고 찾는다."""
        hits = []
        for d in docs:
            in_hist = False
            for i, l in enumerate(d.lines, 1):
                if re.match(r"^#{1,6}\s.*(변경\s?이력|읽는 법|용어)", l):
                    in_hist = True
                elif re.match(r"^#{1,6}\s", l):
                    in_hist = False
                if skip_hist and in_hist:
                    continue
                if rx.search(l):
                    hits.append(rel(d, i))
        return hits

    vague = scan(req_docs, re.compile("|".join(VAGUE_WORDS)))
    res.append(Result("검증 불가 표현", WARN if vague else PASS,
                      f"{len(vague)}곳 — 수치·조건으로 바꿀 수 있는지 확인" if vague else "없음", vague[:MAX_EXAMPLES]))

    applied = [d for d in req_docs if d.rules_applied]
    if not applied:
        res.append(Result("「수 있다」 용법", SKIP, "작성 규칙(RFC 2119) 적용 문서 없음"))
    else:
        loose = scan(applied, re.compile(r"(?<!\*\*할 )(?<!\*\*)수 있다(?!\*\*)"))
        res.append(Result("「수 있다」 용법", WARN if loose else PASS,
                          f"굵지 않은 「수 있다」 {len(loose)}곳 — 허용이면 **할 수 있다**, 가능성이면 「~인 경우가 있다」" if loose else "모두 허용 키워드로 사용",
                          loose[:MAX_EXAMPLES]))
        # 허용 키워드 꼴: 「**누를 수 있다**」처럼 「**할 수 있다**」가 아닌 굵은 꼴 (spec-review 2026-12-03 작성규칙적용 B-15)
        odd = scan(applied, re.compile(r"\*\*(?!할 수 있다\*\*)[^*\n]{0,20}수 있다\*\*"))
        res.append(Result("허용 키워드 꼴", WARN if odd else PASS,
                          f"{len(odd)}곳 — 「~**할 수 있다**」 꼴로 (예: 「**누를 수 있다**」 → 「선택**할 수 있다**」)" if odd else "모두 「**할 수 있다**」",
                          odd[:MAX_EXAMPLES]))
        # 한 문장에 수준 키워드 둘 이상 (작성 규칙 문장 2, 같은 리뷰 P-3·R-17·A-16·A-19·B-10)
        multi = []
        for d in applied:
            code = in_hist = False
            for i, l in enumerate(d.lines, 1):
                if l.strip().startswith("```"):
                    code = not code
                    continue
                if re.match(r"^#{1,6}\s", l):
                    in_hist = bool(re.search(r"변경\s?이력|읽는 법", l))
                if code or in_hist or re.match(r"^\|\s*v\d+\.\d+\s*\|", l):
                    continue
                plain = re.sub(r"「[^」]*」|`[^`]*`", "", l)
                plain = re.sub(r"\*\*(반드시|절대|권장)\*\*\s*[·/,]\s*", "", plain)  # 키워드를 나열한 설명(「**반드시**·**절대**…」)
                for cell in plain.split("|"):
                    # 「**할 수 있다**」로 끝나는 문장은 분리할 때 「다**」가 잘려 키워드를 놓치므로 표지로 바꿔 센다
                    cell = cell.replace("**할 수 있다**", "⟦MAY⟧다")
                    # 문장 끝: 「다」 뒤 괄호 근거(「…한다(D-12, POL-001).」)를 지나 마침표
                    for sent in re.split(r"다(?:\*\*)?(?:\s*\([^()]*(?:\([^()]*\)[^()]*)*\))*\s*\.(?:\s+|$)|다(?:\*\*)?\s*$", cell):
                        if len(KEYWORD_ANY_RE.findall(sent)) + sent.count("⟦MAY⟧") >= 2:
                            multi.append(f"{rel(d, i)} {sent.strip()[:70]}")
                            break
        res.append(Result("한 문장 키워드 둘", WARN if multi else PASS,
                          f"{len(multi)}줄 — 요구 하나에 문장 하나로 나눈다" if multi else "없음", multi[:MAX_EXAMPLES]))

    # 금지어
    if not p.prd:
        res.append(Result("금지어", SKIP, "01-prd.md 없음"))
        return res
    glossary = glossary_lines(p.prd)
    header, rows = table_rows(glossary, "금지어")
    ci = col(header, "금지어")
    if not glossary or ci is None:
        res.append(Result("금지어", SKIP, "「용어」 표(금지어 열) 없음"))
        return res
    words = set()
    for r in rows:
        if len(r) > ci:
            cell = re.sub(r"\(.*?\)|예:|→.*", "", r[ci])
            words |= {w.strip(" 「」\"'`*") for w in re.split(r"[,、/·]", cell)}
    words = {w for w in words if len(w) >= 2}
    if not words:
        res.append(Result("금지어", SKIP, "금지어가 등록되지 않음"))
        return res
    gl_lines = set(glossary)
    hits = []
    for d in p.main_docs:
        for i, l in enumerate(d.lines, 1):
            if l in gl_lines:
                continue
            for w in words:
                if w in l:
                    hits.append(f"「{w}」 — {rel(d, i)}")
    res.append(Result("금지어", WARN if hits else PASS, f"{len(hits)}곳" if hits else f"금지어 {len(words)}개 미사용", hits[:MAX_EXAMPLES]))
    return res


def check_misc(p: Project) -> list[Result]:
    res = []
    tbd = []
    for d in p.main_docs:
        if d is p.brief:
            continue
        for i, l in enumerate(d.lines, 1):
            if re.search(r"\bTBD\b|확인 필요", l):
                tbd.append(rel(d, i))
    res.append(Result("TBD 잔존", WARN if tbd else PASS, f"{len(tbd)}곳" if tbd else "없음", tbd[:MAX_EXAMPLES]))

    open_dir = p.path / "changes" / "open"
    crs = sorted(open_dir.glob("CR-*.md")) if open_dir.is_dir() else []
    det = []
    today = dt.date.today()
    for c in crs:
        txt = c.read_text(encoding="utf-8", errors="replace")
        st = re.search(r"^\|\s*상태\s*\|\s*([^|(]+)", txt, re.M)
        dd = re.search(r"^\|\s*발생일\s*\|\s*(\d{4}-\d{2}-\d{2})", txt, re.M)
        age = f", {(today - dt.date.fromisoformat(dd.group(1))).days}일 경과" if dd else ""
        det.append(f"{c.stem} — {st.group(1).strip() if st else '상태 미상'}{age}")
    res.append(Result("미결 CR", WARN if crs else PASS, f"{len(crs)}건" if crs else "없음", det))
    return res


def state_sets(p: Project) -> dict[str, set[str]]:
    """PRD 「용어」 표에서 이름이 「… 상태」인 행의 `값` 모음 (예: 주문 상태 → {결제대기, 결제완료, …})."""
    out: dict[str, set[str]] = {}
    if not p.prd:
        return out
    for line in glossary_lines(p.prd):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2 and cells[0].endswith("상태"):
            vals = set(re.findall(r"`([^`]+)`", " ".join(cells[1:])))
            if len(vals) >= 2:
                out[cells[0]] = vals
    return out


def check_state_lists(p: Project) -> list[Result]:
    """의사코드의 상태 목록(배열)에서 빠진 상태가 의도인지 — 새 상태를 만들고 목록에 넣지 않는 실수(spec-review 2026-12-03 #2·#5)를 잡는다.
    빠진 상태 이름을 같은 줄 주석(// …)에 적으면 의도로 본다. 상태 전이 표(`상태: [...]`)의 값은 검사하지 않는다."""
    sets = state_sets(p)
    if not p.pol or not sets:
        return [Result("의사코드 상태 목록", SKIP, "정책서 또는 PRD 「용어」 표의 「… 상태」 행이 없음")]
    in_code, hits, checked = False, [], 0
    for i, line in enumerate(p.pol.lines, 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            continue
        code, _, comment = line.partition("//")
        for m in re.finditer(r"\[((?:\s*\"[^\"]+\"\s*,?)+)\]", code):
            items = re.findall(r"\"([^\"]+)\"", m.group(1))
            if len(items) < 2:
                continue
            key = re.search(r"\"?([\w가-힣 ]+)\"?\s*:\s*$", code[:m.start()])   # 상태 전이 표의 키(따옴표 있어도 됨)
            for name, vals in sets.items():
                if not set(items) <= vals:
                    continue
                if key and key.group(1).strip() in vals:
                    continue                                  # 상태 전이 표
                checked += 1
                missing = sorted(v for v in vals - set(items) if v not in comment)
                if missing:
                    hits.append(f"{rel(p.pol, i)} {name} 목록에 없음: {', '.join(missing)} — 의도면 같은 줄 주석에 「제외: …」")
    if not checked:
        return [Result("의사코드 상태 목록", SKIP, "상태 값만으로 된 배열이 없음")]
    return [Result("의사코드 상태 목록", WARN if hits else PASS,
                   f"{len(hits)}/{checked}개 목록에 설명 없는 빠진 상태" if hits else f"상태 목록 {checked}개 — 빠진 상태는 모두 주석에 있음",
                   hits[:MAX_EXAMPLES])]


NEG_RE = re.compile(r"(않는다|않습니다|없다|못한다)[.)(」 ,]|(않는다|없다|못한다)\s*$")


def check_requirement_sentences(p: Project) -> list[Result]:
    """작성 규칙 적용 문서의 요구 문장 — PRD 인수 조건의 수준 키워드, 정책 위반·예외의 부정 평서문(규칙 3), NFR 표 「수준」 열(규칙 4).
    부정 평서문은 휴리스틱이다: 「가입 화면은 없다」 같은 설명도 잡힌다 — 사람이 판단한다."""
    res = []
    prd = p.prd if p.prd and p.prd.rules_applied else None
    if not prd:
        res.append(Result("인수 조건 수준 키워드", SKIP, "작성 규칙 행이 있는 PRD 없음"))
    else:
        ac = [(i, l) for i, l in enumerate(prd.lines, 1) if CHECKBOX_RE.match(l)]
        bad = [f"{rel(prd, i)} {l.strip()[:80]}" for i, l in ac if not KEYWORD_ANY_RE.search(l)]
        res.append(Result("인수 조건 수준 키워드", WARN if bad else PASS,
                          f"{len(bad)}/{len(ac)}줄에 굵은 키워드 없음" if bad else f"인수 조건 {len(ac)}줄 모두 키워드", bad[:MAX_EXAMPLES]))
        header, rows = table_rows(prd.lines, "요구사항", "기준")
        ci_lv, ci_rq = col(header, "수준"), col(header, "요구사항")
        if not rows:
            res.append(Result("NFR 「수준」 열", SKIP, "NFR 표(요구사항·기준 열) 없음"))
        elif ci_lv is None:
            res.append(Result("NFR 「수준」 열", WARN, "NFR 표에 「수준」 열이 없음 (CLAUDE.md 요구의 수준 4)"))
        else:
            bad = []
            for r in rows:
                lv = r[ci_lv].upper().strip(" *") if len(r) > ci_lv else ""
                txt = r[ci_rq] if ci_rq is not None and len(r) > ci_rq else ""
                if lv not in KEYWORDS:
                    bad.append(f"{r[0]} 「수준」 값 「{lv}」")
                elif KEYWORDS[lv] not in txt:
                    bad.append(f"{r[0]} 「수준」 {lv} ↔ 요구사항 문장 키워드 불일치")
            res.append(Result("NFR 「수준」 열", WARN if bad else PASS, f"{len(bad)}행" if bad else f"NFR {len(rows)}행 일치", bad[:MAX_EXAMPLES]))
    pol = p.pol if p.pol and p.pol.rules_applied else None
    if not pol:
        res.append(Result("부정 평서문 (정책 위반·예외)", SKIP, "작성 규칙 행이 있는 정책서 없음"))
    else:
        hits, marked = [], 0
        for sid, ln, lines in sections(pol, "POL"):
            mode, code = None, False
            for k, l in enumerate(lines):
                if l.strip().startswith("```"):
                    code = not code
                    continue
                m = re.match(r"^- \*\*(규칙|적용 시점|위반|예외|관련|검증)", l)
                if m:
                    mode = m.group(1)
                if code or mode not in ("위반", "예외"):
                    continue
                if DESC_MARK_RE.search(l):  # 사람이 범위 설명으로 판정한 줄 (CLAUDE.md 요구의 수준 3)
                    marked += 1
                    continue
                plain = re.sub(r"「[^」]*」|`[^`]*`", "", l)
                for sent in re.split(r"(?<=[.다])\s+", plain):
                    if NEG_RE.search(sent) and not KEYWORD_ANY_RE.search(sent):
                        hits.append(f"`{sid}` {rel(pol, ln + k)} {sent.strip()[:70]}")
                        break
        note = f" (설명 표시 {marked}줄 제외)" if marked else ""
        res.append(Result("부정 평서문 (정책 위반·예외)", WARN if hits else PASS,
                          (f"{len(hits)}줄 — 금지면 **절대** ~해서는 안 된다, 설명이면 줄 끝에 `<!-- 설명 -->`" if hits else "없음") + note,
                          hits[:MAX_EXAMPLES]))
    return res


SUPERSEDED_RE = re.compile(r"→\s*(?:[^|]*?\s)?(D-\d+)[^|]*?로 바뀜")
OLD_PHRASE_RE = re.compile(r"옛 표현\s*[:：]\s*((?:「[^」]+」\s*[,·]?\s*)+)")
HISTORY_LINE_RE = re.compile(r"^\s*(\|\s*v\d+\.\d+\s*\||[-*]\s*\*\*변경\*\*\s*:|[-*]\s*\[[ xX]\])")


def check_superseded(p: Project) -> list[Result]:
    """바뀐 결정의 옛 표현이 산출물에 남았는지 — 결정을 바꾸고 일부 문서만 고치는 실수(spec-review 2026-12-03 #10 ~ #12·#16·#28)를 잡는다.
    minutes/ 결정 표에서 「→ D-yy로 바뀜」이 붙은 행의 「옛 표현: 「…」, 「…」」를 읽고, 산출물(.md·.html)에서 그 표현을 찾는다.
    변경 이력 행, TC 「변경」 줄, 체크리스트 줄, 바꾼 결정(D-yy)을 함께 적은 줄(바뀐 사실을 설명하는 줄)은 세지 않는다."""
    mdir = p.path / "minutes"
    rows = []
    for f in sorted(mdir.glob("*.md")) if mdir.is_dir() else []:
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if re.match(r"^\|\s*\**D-\d+", line) and "로 바뀜" in line:
                rows.append(line)
    if not rows:
        return [Result("바뀐 결정의 옛 표현", SKIP, "minutes/ 결정 표에 「→ D-xx로 바뀜」 행이 없음")]
    targets: list[Doc] = list(p.main_docs) + [d for d in (load(h) for h in p.screen_htmls) if d]
    hits, registered = [], 0
    for row in rows:
        new_ids = set(SUPERSEDED_RE.findall(row))
        old_id = re.match(r"^\|\s*\**(D-\d+)", row).group(1)
        phrases = [ph for m in OLD_PHRASE_RE.finditer(row) for ph in re.findall(r"「([^」]+)」", m.group(1))]
        if not phrases:
            continue
        registered += 1
        for ph in phrases:
            for d in targets:
                for i, l in enumerate(d.lines, 1):
                    if ph not in l or HISTORY_LINE_RE.match(l) or any(n in l for n in new_ids):
                        continue
                    hits.append(f"「{ph}」({old_id} → {', '.join(sorted(new_ids))}) — {rel(d, i)}")
    if not registered:
        return [Result("바뀐 결정의 옛 표현", SKIP, f"바뀐 결정 {len(rows)}행에 「옛 표현: 「…」」 표기가 없음")]
    return [Result("바뀐 결정의 옛 표현", WARN if hits else PASS,
                   f"{len(hits)}곳에 옛 표현이 남음" if hits else f"옛 표현을 적은 바뀐 결정 {registered}/{len(rows)}행 — 남은 곳 없음",
                   hits[:MAX_EXAMPLES * 3])]


CHECKS = [check_refs, check_prd, check_policy, check_state_lists, check_superseded, check_requirement_sentences, check_screens, check_tc, check_versions, check_language, check_misc]


def lint(path: Path, brief: bool) -> int:
    p = Project(path)
    results: list[Result] = []
    for fn in CHECKS:
        try:
            results.extend(fn(p))
        except Exception as e:  # 검사 실패를 통과로 보고하지 않는다
            results.append(Result(fn.__name__, SKIP, f"검사 실행 실패: {type(e).__name__}: {e}"))
    counts = {s: sum(1 for r in results if r.status == s) for s in (FAIL, WARN, PASS, SKIP)}
    print(f"\n## {p.name}  — {FAIL} {counts[FAIL]} · {WARN} {counts[WARN]} · {PASS} {counts[PASS]} · {SKIP} {counts[SKIP]}\n")
    print("| 검사 | 결과 | 내용 |\n|---|---|---|")
    for r in sorted(results, key=lambda r: ORDER[r.status]):
        print(f"| {r.name} | {r.status} | {r.summary} |")
    if not brief:
        for r in results:
            if r.details and r.status in (FAIL, WARN):
                print(f"\n**{r.status} {r.name}**")
                for line in r.details[:40]:
                    print(f"- {line}")
                if len(r.details) > 40:
                    print(f"- … 외 {len(r.details) - 40}건")
    return counts[FAIL]


def main() -> int:
    ap = argparse.ArgumentParser(description="PlanLoop 기획 산출물 기계 검사")
    ap.add_argument("projects", nargs="*", help="projects/<이름> 경로")
    ap.add_argument("--all", action="store_true", help="projects/ 아래 모든 프로젝트")
    ap.add_argument("--brief", action="store_true", help="요약 표만 출력")
    a = ap.parse_args()
    targets = [Path(x).resolve() for x in a.projects]
    if a.all:
        targets += sorted(d for d in (ROOT / "projects").iterdir() if d.is_dir())
    if not targets:
        ap.error("프로젝트 경로나 --all 을 지정한다")
    fails = 0
    for t in targets:
        if not t.is_dir():
            print(f"\n## {t.name} — {SKIP} 폴더 없음")
            continue
        fails += lint(t, a.brief)
    print(f"\n---\n검사 기준: CLAUDE.md 완료 정의·정합성 규칙. 판단이 필요한 항목(문구 원문, 의미상 위반 케이스, 2페이지 분량)은 /plan-status 가 이어서 본다.")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
