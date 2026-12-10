#!/usr/bin/env python3
"""Fetch per-course major restrictions from the VT timetable (Banner).

The catalog only mentions major restrictions for a handful of courses; Banner
carries them for real, per section, as one of:

    Major: None
    Major: Available to All Majors EXCEPT: CPE , CS
    Major: (CS MAJORS ONLY)

Writes banner_restrictions.json: {code: {policy, majors, term, sections}}.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from pathlib import Path

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36")
BASE = "https://selfservice.banner.vt.edu/ssb/"
SEARCH = BASE + "HZSKVTSC.P_ProcRequest"
COMMENTS = BASE + "HZSKVTSC.P_ProcComments"
# Terms tried in order; a course is attributed to the first term that offers it.
TERMS = ["202701", "202609", "202612"]   # Spring 2027, Fall 2026, Winter 26-27
CACHE = Path(".banner_cache.json")

_opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(CookieJar()))

SECTION_RE = re.compile(
    r"P_ProcComments\?CRN=(\d+)&TERM=(\w+)&YEAR=(\d+)&SUBJ=([A-Z]+)&CRSE=([0-9A-Z]+)")

MODALITIES = {
    "Face-to-Face Instruction": "in_person",
    "Hybrid (F2F & Online Instruc.)": "hybrid",
    "Online with Synchronous Mtgs.": "online_sync",
    "Online: Asynchronous": "online_async",
}
MAJOR_RE = re.compile(r"Major:\|(.{0,400}?)\|\s*Minor:", re.S)


def fetch(url, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers={"User-Agent": UA})
    with _opener.open(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def sections(subject, term):
    """One record per section, including the delivery modality from the results table."""
    html = fetch(SEARCH, {
        "TERMYEAR": term, "subj_code": subject, "CRSE_NUMBER": "", "crn": "",
        "CORE_CODE": "%", "CAMPUS": "0", "SCHDTYPE": "%", "open_only": "",
        "sess_code": "%", "inst_name": "", "BTN_PRESSED": "FIND class sections",
    })
    out = []
    for row in re.split(r"<tr[^>]*>", html, flags=re.I):
        m = SECTION_RE.search(row)
        if not m:
            continue
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)]
        modality = next((MODALITIES[c] for c in cells if c in MODALITIES), None)
        out.append((*m.groups(), modality))
    return out


def restriction(crn, term, year, subj, crse):
    url = (f"{COMMENTS}?CRN={crn}&TERM={term}&YEAR={year}&SUBJ={subj}"
           f"&CRSE={crse}&history=N")
    html = re.sub(r"<[^>]+>", "|", fetch(url))
    m = MAJOR_RE.search(html)
    return re.sub(r"\s+", " ", m.group(1).replace("|", " ")).strip() if m else None


def classify(text):
    """'None' -> open; 'EXCEPT: A, B' -> except; '(A, B MAJORS ONLY)' -> only."""
    if text is None:
        return None, []
    t = " ".join(text.split()).strip("() ")
    if t.lower().startswith("none"):
        return "open", []
    m = re.match(r"(?i)Available to All Majors EXCEPT:\s*(.+)", t)
    if m:
        return "except", [c.strip() for c in m.group(1).split(",") if c.strip()]
    m = re.match(r"(?i)(.+?)\s*MAJORS ONLY", t)
    if m:
        return "only", [c.strip() for c in m.group(1).split(",") if c.strip()]
    return None, []


def main():
    terms = sys.argv[1:] or TERMS
    catalog = json.loads(Path("no_prereq_vt_classes.json").read_text(encoding="utf-8"))
    wanted = {c["code"] for c in catalog["courses"]}
    subjects = sorted({c["subject"] for c in catalog["courses"]})
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}

    print(f"{len(subjects)} subjects, terms {terms}", file=sys.stderr)
    for term in terms:
        with ThreadPoolExecutor(max_workers=4) as pool:
            found = list(pool.map(lambda s: sections(s, term), subjects))
        first_crn, modalities = {}, {}
        for rows in found:
            for crn, t, yr, subj, crse, modality in rows:
                code = f"{subj} {crse}"
                first_crn.setdefault(code, (crn, t, yr, subj, crse))
                if modality:
                    modalities.setdefault(code, set()).add(modality)
        for code, mods in modalities.items():
            cache.setdefault(code, {"text": None, "term": term})["modalities"] = sorted(mods)
        print(f"  {term}: {sum(len(r) for r in found)} sections, "
              f"{len(first_crn)} distinct courses", file=sys.stderr)

        todo = [k for k in first_crn if k not in cache]
        print(f"  fetching {len(todo)} restriction pages "
              f"({len(cache)} cached)", file=sys.stderr)

        def work(code, _fc=first_crn, _term=term):
            time.sleep(0.05)
            return code, restriction(*_fc[code]), _term

        done = 0
        with ThreadPoolExecutor(max_workers=4) as pool:
            for code, text, t in pool.map(work, todo):
                cache[code] = {"text": text, "term": t}
                done += 1
                if done % 250 == 0:
                    print(f"    {done}/{len(todo)}", file=sys.stderr)
                    CACHE.write_text(json.dumps(cache, indent=0))

        CACHE.write_text(json.dumps(cache, indent=0))

    out = {}
    for code, entry in cache.items():
        if code not in wanted:
            continue
        policy, majors = classify(entry["text"])
        out[code] = {"policy": policy, "majors": majors,
                     "term": entry["term"], "modalities": entry.get("modalities", []),
                     "raw": entry["text"]}
    Path("banner_restrictions.json").write_text(json.dumps(out, indent=1))

    from collections import Counter
    print(Counter(v["policy"] for v in out.values()), file=sys.stderr)
    print(f"wrote banner_restrictions.json for {len(out)} courses", file=sys.stderr)
    merge(out)


def merge(restrictions):
    """Fold the Banner policies into the catalog JSON + data.js (fields the webapp reads)."""
    data = json.loads(Path("no_prereq_vt_classes.json").read_text(encoding="utf-8"))
    rows, covered = [], 0
    for c in data["courses"]:
        r = restrictions.get(c["code"])
        covered += bool(r)
        rows.append({
            "code": c["code"], "subject": c["subject"], "number": c["number"],
            "title": c["title"], "lecture": c.get("lecture"),
            "credits_min": c.get("credits_min"), "credits_max": c.get("credits_max"),
            "major_policy": r["policy"] if r else None,
            "major_codes": r["majors"] if r else [],
            "modalities": r["modalities"] if r else [],
            "timetable_term": r["term"] if r else None,
            "description": c["description"],
        })
    data["courses"] = rows
    data["restriction_source"] = ("https://selfservice.banner.vt.edu/ssb/ (HZSKVTSC) "
                                  + ", ".join(TERMS))
    payload = json.dumps(data, indent=2, ensure_ascii=False)
    Path("no_prereq_vt_classes.json").write_text(payload, encoding="utf-8")
    Path("data.js").write_text("const DATA = " + payload + ";\n", encoding="utf-8")
    print(f"merged: {covered}/{len(rows)} courses have restriction data "
          f"({covered / len(rows):.0%})", file=sys.stderr)


if __name__ == "__main__":
    main()
