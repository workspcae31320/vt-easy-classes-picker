# VT Easy Classes Picker

Virginia Tech courses whose catalog description lists **no prerequisites or
corequisites** — 3,929 of them — plus a browser and a CLI over the same data.

Data source: the [VT course catalog](https://catalog.vt.edu) (CourseLeaf `ribbit`
endpoint). Courses whose text mentions a prerequisite, corequisite, or enrollment
(`Pre: ...`) requirement are excluded.

## Files

| File | What it is |
|---|---|
| `index.html` | Landing page |
| `browse.html` | Browse / search / filter (`style.css`, `app.js`, `data.js`) |
| `cli.py` | Command-line interface |
| `build.py` | Re-scrapes the catalog and regenerates the JSON and `data.js` |
| `restrictions.py` | Pulls major restrictions from VT Banner and merges them in |
| `no_prereq_vt_classes.json` | The dataset |

## Usage

Open `index.html` in a browser.

```bash
python3 cli.py --count                        # 3,929 courses
python3 cli.py --count --lecture-only         # 2,075 lectures
python3 cli.py --credits 1 --lecture-only     # one-credit lectures
python3 cli.py --majors open                  # open to all majors
python3 cli.py --majors except                # excludes some majors
python3 cli.py --majors only                  # specific majors only
python3 cli.py --modality online_async        # online, no set meeting time
python3 cli.py --level 4 --lecture-only       # 400-level lectures
python3 cli.py quantum --subject PHYS         # search code, title, description
python3 cli.py --page 2 --per-page 50         # pagination
python3 cli.py --text                         # human-readable output (JSON by default)
```

All filters combine: `--subject`, `--level`, `--credits`, `--majors`, `--modality`,
`--lecture-only`, and query terms (AND'd).

## Dataset

```json
{
  "code": "AAD 1204",
  "subject": "AAD",
  "number": "1204",
  "title": "Thinking Globally",
  "lecture": true,
  "credits_min": 1,
  "credits_max": 1,
  "major_policy": "except",
  "major_codes": ["CPE", "CS", "DCC", "SC"],
  "modalities": ["in_person"],
  "timetable_term": "202701",
  "description": "..."
}
```

- `lecture` is `false` for activity slots: special/independent/directed study,
  undergraduate research, thesis, dissertation, internship, practicum, field study,
  study abroad, colloquium, tutorial, co-op, project and report, enrollment.
- `credits_min`/`credits_max` come from the catalog's `(3 credits)` / `(1-19 credits)`
  notation and are equal for fixed-credit courses.
- `major_policy` comes from the VT **timetable** (Banner), not the catalog text, which
  almost never states it: `"open"` (all majors), `"except"` (excludes the departments in
  `major_codes`, e.g. CS 1014 is not for CPE/CS/DCC/SC), `"only"` (limited to
  `major_codes`), or `null` when the course was not offered in any scanned term.
  1,695 of 3,929 courses (43%) have this data; the rest are listed in the catalog but
  not currently offered.
- `modalities` lists the delivery formats of the course's sections: `in_person`, `hybrid`,
  `online_sync`, `online_async`. Empty when no section was found or all sections are
  arranged (independent study, thesis).

## Rebuilding

```bash
python3 build.py          # re-scrapes catalog.vt.edu (~150 requests, a few minutes)
python3 restrictions.py   # ~2,500 Banner requests; caches in .banner_cache.json
```

`build.py` writes the catalog fields (`lecture`, credits, description) to
`no_prereq_vt_classes.json` and `data.js`, deduped by course code. `restrictions.py`
then adds `major_policy` / `major_codes` / `restriction_term` from the timetable for
Spring 2027, Fall 2026 and Winter 2027 (it keeps a cache, so repeat runs only fetch
new courses).

Not affiliated with Virginia Tech. Course information changes; confirm with the registrar.
