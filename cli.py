#!/usr/bin/env python3
"""Machine-friendly interface to the VT no-prereq course data.

Same features as browse.html: full-text search, subject and course-level
filters, hiding non-lecture courses, and pagination. Emits JSON by default;
pass --text for human-readable output.

Examples:
  cli.py --count                          # how many courses total
  cli.py --subjects                       # discover subject codes
  cli.py --level 4 --lecture-only         # 400-level lectures only
  cli.py quantum --subject PHYS           # search code/title/description
  cli.py "machine learning" --page 2 --per-page 5
  cli.py --count --subject CS --lecture-only
"""
import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

SUBJECT_NAMES = {"ASPT": "Alliance for Social, Political, Ethical & Cultural Thought (ASPECT)", "GRAD": "Graduate School (Interdisciplinary)", "MED": "School of Medicine (VTCSOM)", "ACIS": "Accounting & Information Systems", "ADV": "Advertising", "AOE": "Aerospace and Ocean Engineering", "AFST": "Africana Studies", "ALCE": "Agr, Leadership, & Comm. Ed.", "AAEC": "Agricultural and Applied Econo", "ALS": "Agriculture and Life Sciences", "AT": "Agriculutral Technology", "AINS": "American Indian Studies", "APSC": "Animal and Poultry Sciences", "APS": "Appalachian Studies", "AHRM": "Apparel, Housing, & Resour Mgt", "ARBC": "Arabic", "ARCH": "Architecture", "AAD": "Architecture, Arts, and Design", "ART": "Art and Art History", "BDS": "Behavioral Decision Science", "BCHM": "Biochemistry", "BIOL": "Biological Sciences", "BSE": "Biological Systems Engineering", "BMVS": "Biomed & Veterinary Sciences", "BMSP": "Biomed Sci & Pathobiology", "BMES": "Biomedical Engr & Sciences", "BC": "Building Construction", "BUS": "Business", "BIT": "Business Information Tech", "EDCT": "Career and Technical Education", "CHE": "Chemical Engineering", "CHEM": "Chemistry", "CHN": "Chinese", "CINE": "Cinema", "CEE": "Civil and Environmental Engineering", "CLA": "Classics", "COS": "College of Science", "COMM": "Communication", "CMST": "Communication Studies", "CMDA": "Comp Modeling & Data Analytics", "CS": "Computer Science", "CEM": "Construction Engineering & Mgt", "CONS": "Consumer Studies", "CEP": "Cooperative Education Program", "CRIM": "Criminology", "CSES": "Crop and Soil Environmental Science", "DASC": "Dairy Science", "DANC": "Dance", "ECON": "Economics", "EDCO": "Education, Counseling", "EDCI": "Education, Curriculum and Instruction", "EDEP": "Educational Psychology", "ECE": "Electrical & Computer Engineering", "ENGR": "Engineering", "ENGE": "Engineering Education", "ESM": "Engineering Science and Mechanics", "ENGL": "English", "ENT": "Entomology", "ENSC": "Environmental Science", "FCS": "Family and Consumer Science", "FMD": "Fashion Merchandising & Design", "FIN": "Finance, Insurance, and Business", "FNAD": "Financial Aid", "FA": "Fine Arts", "FIW": "Fish and Wildlife Sciences", "FST": "Food Science and Technology", "FL": "Foreign Language", "FREC": "Forest Resources & Environmental Conservation", "VT": "Free Elective", "FR": "French", "GEOG": "Geography", "GEOS": "Geosciences", "GER": "German", "GR": "Greek", "HEB": "Hebrew", "HIST": "History", "HORT": "Horticulture", "HTM": "Hospitality and Tourism Management", "HD": "Human Development", "HNFE": "Human Nutrition, Foods, and Exercise", "HUM": "Humanities", "NDIG": "Indigenous Studies", "ISE": "Industrial and Systems Engineering", "IDS": "Industrial Design", "EDIT": "Instructional Design & Tech", "ISC": "Integrated Science", "ITDS": "Interior Design", "IS": "International Studies", "ITAL": "Italian", "JPN": "Japanese", "JMC": "Journalism and Mass Communication", "JUD": "Judaic Studies", "LAR": "Landscape Architecture", "LAT": "Latin", "LDRS": "Leadership Studies", "LAHS": "Liberal Arts and Human Science", "MGT": "Management", "MKTG": "Marketing", "MSE": "Materials Science and Engineering", "MATH": "Mathematics", "ME": "Mechanical Engineering", "MTRG": "Meteorology", "MN": "Military Navy", "MS": "Military Sciences (AROTC)", "AS": "Military, Aerospace Studies", "MINE": "Mining and Minerals Engineerin", "MUS": "Music", "NANO": "Nanoscience", "NR": "Natural Resources", "NEUR": "Neuroscience", "NSEG": "Nuclear Science & Engineering", "PSVP": "Peace Studies", "PHIL": "Philosophy", "PPE": "Philosophy, Politics, and Econ", "PHYS": "Physics", "PPWS": "Plant Pathology, Physiology, and Weed Science", "PSCI": "Political Science", "PHS": "Population Health Sciences", "PORT": "Portuguese", "PM": "Property Management", "PSYC": "Psychology", "PR": "Public Relations", "REAL": "Real Estate", "RLCL": "Religion and Culture", "RED": "Residential Environment & Design", "RUS": "Russian", "SPES": "School of Plant & Environmental Science", "SPIA": "School of Pub & International Affairs", "STS": "Science Technology Studies", "STL": "Science, Technology, & Law", "SOC": "Sociology", "SPAN": "Spanish", "STAT": "Statistics", "SUMA": "Summer Academy", "SBIO": "Sustainable Biomaterials", "SYSB": "Systems Biology", "EDTE": "Technology Education", "TA": "Theatre and Cinema", "TBMH": "Trans Biol Medicine & Health", "UNIV": "University Course Series", "UH": "University Honors Program", "REG": "University Registrar", "UAP": "Urban Affairs and Planning", "WATR": "Water", "WGS": "Women's and Gender Studies"}

# Mirrors NONTRAD / isNonTrad in app.js exactly.
NONTRAD = re.compile(
    r"\bstudy abroad\b|\btravel abroad\b|\bstudy tour\b"
    r"|\b(indepdendent|independent|directed|individual|special)\s+(study|studies|research|reading)\b"
    r"|\b(undergraduate|graduate|doctoral)\s+research\b"
    r"|\bresearch\s+(and|project|experience)\b|^research$"
    r"|\bthesis\b|\bdissertation\b|\binternship\b|\bpracticum\b"
    r"|\bfield\s+(study|studies|work|experience)\b"
    r"|\bcolloquium\b|\btutorial\b|\bco-op\b|\bcooperative\s+education\b"
    r"|\bproject\s+and\s+report\b|\benrollment\b",
    re.IGNORECASE,
)
NONTHESIS = re.compile(r"\bnon-?thesis\b", re.IGNORECASE)


def is_non_lecture(c):
    return bool(NONTRAD.search(c["title"])) and not NONTHESIS.search(c["title"])


def credits_label(c):
    """'3 cr' for fixed credit values, '1-19 cr' for ranges, '' if unknown."""
    lo, hi = c.get("credits_min"), c.get("credits_max")
    if lo is None:
        return ""
    return f"{lo} cr" if lo == hi else f"{lo}-{hi} cr"


def filter_courses(courses, terms, subject=None, level=None, lecture_only=False, credits=None):
    """Same matching rules as the CLI and the webapp."""
    terms = [t.lower() for t in terms if t.strip()]
    out = []
    for c in courses:
        if subject and c["subject"] != subject.upper():
            continue
        if level and c["number"][0] != level:
            continue
        if credits is not None:
            lo, hi = c.get("credits_min"), c.get("credits_max")
            if lo is None or not (lo <= credits <= hi):
                continue
        if lecture_only and is_non_lecture(c):
            continue
        if terms:
            fields = (c["code"].lower(), c["title"].lower(), c["description"].lower())
            if not all(any(t in f for f in fields) for t in terms):
                continue
        out.append(c)
    return out


def serve(path, port):
    """Tiny JSON API over the course data, for quiz.html and other clients."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import urlparse, parse_qs

    data = json.loads(Path(path).read_text(encoding="utf-8"))
    courses = data["courses"]

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            u = urlparse(self.path)
            qs = {k: v[0] for k, v in parse_qs(u.query).items()}
            if u.path == "/api/courses":
                m = filter_courses(courses, qs.get("q", "").split(),
                                   qs.get("subject"), qs.get("level"),
                                   qs.get("lecture_only", "") in ("1", "true", "yes"),
                                   int(qs["credits"]) if qs.get("credits", "").lstrip("-").isdigit() else None)
                body = {"total": data["count"], "matches": len(m), "courses": m}
            elif u.path == "/health":
                body = {"ok": True}
            else:
                self.send_error(404)
                return
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, fmt, *a):
            pass

    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


def emit(obj, text):
    if text:
        print(obj)
    else:
        json.dump(obj, sys.stdout, indent=2, ensure_ascii=False)
        print()


def main():
    ap = argparse.ArgumentParser(
        prog="cli.py",
        description="Query VT courses with no prerequisites (same filters as browse.html).",
        epilog="Query terms are substrings matched case-insensitively against "
               "code, title, and description; all terms must match (AND).",
    )
    ap.add_argument("query", nargs="*", help="search terms")
    ap.add_argument("--subject", help="subject code, e.g. CS (see --subjects)")
    ap.add_argument("--level", help="course level: first digit of the course number, e.g. 4")
    ap.add_argument("--credits", type=int, metavar="N",
                    help="courses offered for N credits (a 1-19 credit course matches any N in range)")
    ap.add_argument("--lecture-only", action="store_true",
                    help="hide non-lecture courses (research, thesis, study abroad, "
                         "internship, etc.) — same as the webapp's checkbox")
    ap.add_argument("--page", type=int, default=1, help="1-based page number (default 1)")
    ap.add_argument("--per-page", type=int, default=20, help="results per page (default 20)")
    ap.add_argument("--text", action="store_true", help="human-readable output instead of JSON")
    ap.add_argument("--count", action="store_true", help="print only the match count")
    ap.add_argument("--subjects", action="store_true", help="list subject codes with names and counts")
    ap.add_argument("--levels", action="store_true", help="list course levels with counts")
    ap.add_argument("--serve", nargs="?", const=8765, metavar="PORT",
                    help="run a local JSON API on PORT (default 8765) for quiz.html")
    ap.add_argument("--data", default=str(Path(__file__).parent / "no_prereq_vt_classes.json"),
                    help="path to the course JSON (default: next to this script)")
    args = ap.parse_args()

    if args.serve:
        port = int(args.serve)
        print(f"serving {args.data} on http://127.0.0.1:{port} (open quiz.html)", file=sys.stderr)
        serve(args.data, port)
        return

    data = json.loads(Path(args.data).read_text(encoding="utf-8"))
    courses = data["courses"]

    if args.page < 1:
        print("warning: --page must be >= 1; using 1", file=sys.stderr)
        args.page = 1
    if args.per_page < 1:
        print("warning: --per-page must be >= 1; using 1", file=sys.stderr)
        args.per_page = 1

    if args.subjects:
        counts = Counter(c["subject"] for c in courses)
        rows = [{"subject": s, "name": SUBJECT_NAMES.get(s), "count": counts[s]}
                for s in sorted(counts)]
        if args.text:
            for r in rows:
                name = f" — {r['name']}" if r["name"] else ""
                print(f"{r['subject']:<6} {r['count']:>5}{name}")
        else:
            emit(rows, False)
        return

    if args.levels:
        counts = Counter(c["number"][0] for c in courses)
        rows = [{"level": lv, "count": counts[lv]} for lv in sorted(counts)]
        if args.text:
            for r in rows:
                label = f"{r['level']}000-level" if r["level"].isdigit() else r["level"]
                print(f"{label:<14} {r['count']:>5}")
        else:
            emit(rows, False)
        return

    matches = filter_courses(courses, args.query, args.subject, args.level, args.lecture_only,
                             args.credits)

    if args.count:
        emit(str(len(matches)) if args.text else {"matches": len(matches)}, args.text)
        return

    per = args.per_page
    pages = max(1, math.ceil(len(matches) / per))
    page = min(args.page, pages)
    if page != args.page:
        print(f"warning: page {args.page} out of range; using {pages}", file=sys.stderr)
    slice_ = matches[(page - 1) * per: page * per]

    if args.text:
        for c in slice_:
            tag = " [non-lecture]" if is_non_lecture(c) else ""
            cr = credits_label(c)
            print(f"{c['code']:<14} {c['title']}{' (' + cr + ')' if cr else ''}{tag}")
        print(f"-- showing {len(slice_)} of {len(matches)} matches, page {page} of {pages} --",
              file=sys.stderr)
        return

    emit({
        "source": data["source"],
        "generated": data["generated"],
        "total": data["count"],
        "matches": len(matches),
        "page": page,
        "per_page": per,
        "pages": pages,
        "courses": [
            {
                "code": c["code"],
                "subject": c["subject"],
                "number": c["number"],
                "title": c["title"],
                "non_lecture": is_non_lecture(c),
                "credits_min": c.get("credits_min"),
                "credits_max": c.get("credits_max"),
                "description": c["description"],
            }
            for c in slice_
        ],
    }, False)


if __name__ == "__main__":
    main()