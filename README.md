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
| `no_prereq_vt_classes.json` | The dataset |

## Usage

Open `index.html` in a browser.

```bash
python3 cli.py --count                        # 3,929 courses
python3 cli.py --count --lecture-only         # 2,075 lectures
python3 cli.py --credits 1 --lecture-only     # one-credit lectures
python3 cli.py --majors open                  # non-majors explicitly welcome
python3 cli.py --level 4 --lecture-only       # 400-level lectures
python3 cli.py quantum --subject PHYS         # search code, title, description
python3 cli.py --page 2 --per-page 50         # pagination
python3 cli.py --text                         # human-readable output (JSON by default)
```

All filters combine: `--subject`, `--level`, `--credits`, `--majors`, `--lecture-only`,
and query terms (AND'd).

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
  "major_restriction": null,
  "description": "..."
}
```

- `lecture` is `false` for activity slots: special/independent/directed study,
  undergraduate research, thesis, dissertation, internship, practicum, field study,
  study abroad, colloquium, tutorial, co-op, project and report, enrollment.
- `credits_min`/`credits_max` come from the catalog's `(3 credits)` / `(1-19 credits)`
  notation and are equal for fixed-credit courses.
- `major_restriction` is `"restricted"` (majors/minors only), `"open"` (non-majors
  explicitly welcome), or `null`. **Only 16 of 3,929 entries state this at all**, so
  `null` means the catalog is silent — not that non-majors are welcome.

## Rebuilding

```bash
python3 build.py    # re-scrapes catalog.vt.edu (~150 requests, a few minutes)
```

Writes `no_prereq_vt_classes.json` and `data.js` from one payload, deduped by course
code, with `lecture` and the credit range computed at build time.

Not affiliated with Virginia Tech. Course information changes; confirm with the registrar.
