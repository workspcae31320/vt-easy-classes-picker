#!/usr/bin/env python3
"""Build no_prereq_vt_classes.json from VT's CourseLeaf catalog (catalog.vt.edu)."""
import html
import json
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

from cli import is_non_lecture  # single source of truth for the non-lecture classifier

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}
BASE = "https://catalog.vt.edu/ribbit/?page=getcourse.rjs&subject={}"

SUBJECTS = """aad aaec acis adv afst ahrm ains alce als aoe aps apsc arbc arch art as at bc bchm bds biol bit bmes bmsp bmvs bse bus cee cem cep che chem chn cine cla cmda cmst comm cons cos crim cs cses danc dasc ece econ edci edco edct edep edit edte enge engl engr ensc ent esm fa fcs fin fiw fl fmd fnad fr frec fst geog geos ger gr hd heb hist hnfe hort htm hum ids is isc ise ital itds jmc jpn jud lahs lar lat ldrs math me mgt mine mktg mn ms mse mtrg mus nano ndig neur nr nseg phil phs phys pm port ppe ppws pr psci psvp psyc real red reg rlcl rus sbio soc span spes spia stat stl sts suma sysb ta tbmh uap uh univ vt watr wgs""".split()

TAG_RE = re.compile(r"<[^>]+>")
PREREQ_RE = re.compile(r"prerequisit|pre-requisit|\bpre:", re.IGNORECASE)
CREDITS_RE = re.compile(r"\(\s*(\d+(?:\.\d+)?)\s*(?:[-\u2013\u2014]\s*(\d+(?:\.\d+)?))?\s*credits?\s*\)", re.IGNORECASE)


MAJORS_OPEN = re.compile(r"\bnon-?majors?\b", re.IGNORECASE)
MAJORS_ONLY = re.compile(
    r"\b(?:majors?|minors?)\b[^.]{0,20}\bonly\b"
    r"|\bonly for\b[^.]{0,60}\b(?:majors?|minors?)\b"
    r"|\brestrict\w*\s+to\b[^.]{0,60}\b(?:majors?|minors?)\b",
    re.IGNORECASE,
)


def parse_major_restriction(description):
    """'open' when non-majors are explicitly welcomed, 'restricted' when majors/minors only.

    The catalog states this for only ~16 of 3,929 courses; everything else returns None
    (unknown), which must not be read as "open".
    """
    if MAJORS_OPEN.search(description):
        return "open"
    if MAJORS_ONLY.search(description):
        return "restricted"
    return None


def parse_credits(description):
    """'(3 credits)' -> (3, 3); '(1-19 credits)' -> (1, 19); no match -> (None, None)."""
    m = CREDITS_RE.search(description)
    if not m:
        return None, None
    lo = float(m.group(1))
    hi = float(m.group(2)) if m.group(2) else lo
    tidy = lambda x: int(x) if x == int(x) else x
    return tidy(lo), tidy(hi)


def fetch(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def clean(text):
    text = TAG_RE.sub(" ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def main():
    courses = []
    seen = set()
    errors = []
    for subj in SUBJECTS:
        raw = fetch(BASE.format(subj))
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as e:
            errors.append(f"{subj}: parse error: {e}")
            continue
        for course in root.findall("course"):
            code = course.get("code", "")
            if code in seen:  # the endpoint can repeat a course within a subject
                continue
            seen.add(code)
            block = course.findtext(".") or ""
            # title is in the detail-title span
            title_m = re.search(r'detail-title[^>]*>(.*?)</span>', block, re.S)
            title = clean(title_m.group(1)).lstrip("- ").strip() if title_m else ""
            # full plain text of the block
            full = clean(block)
            if PREREQ_RE.search(full):
                continue
            m = re.match(r"([A-Z]+)\s+(\S+)", code)
            record = {
                "code": code,
                "subject": m.group(1) if m else subj.upper(),
                "number": m.group(2) if m else "",
                "title": title,
                "description": full,
            }
            record["lecture"] = not is_non_lecture(record)
            record["credits_min"], record["credits_max"] = parse_credits(full)
            record["major_restriction"] = parse_major_restriction(full)
            courses.append({k: record[k] for k in
                            ("code", "subject", "number", "title", "lecture",
                             "credits_min", "credits_max", "major_restriction",
                             "description")})
        time.sleep(0.3)

    out = {
        "source": "https://catalog.vt.edu (CourseLeaf ribbit endpoint)",
        "generated": time.strftime("%Y-%m-%d"),
        "count": len(courses),
        "note": "Courses whose catalog description contains no prerequisite/corequisite text. Enrollment prerequisites ('Pre: ...') are also excluded.",
        "courses": courses,
    }
    payload = json.dumps(out, indent=2, ensure_ascii=False)
    with open("no_prereq_vt_classes.json", "w", encoding="utf-8") as f:
        f.write(payload)
    with open("data.js", "w", encoding="utf-8") as f:
        f.write("const DATA = " + payload + ";\n")
    print(f"wrote {len(courses)} courses -> no_prereq_vt_classes.json, data.js", file=sys.stderr)
    if errors:
        print("ERRORS:", file=sys.stderr)
        for e in errors:
            print(" ", e, file=sys.stderr)


if __name__ == "__main__":
    main()
