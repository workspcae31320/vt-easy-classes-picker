# VT Easy Classes Picker

**[workspcae31320.github.io/vt-easy-classes-picker](https://workspcae31320.github.io/vt-easy-classes-picker/)**

Every Virginia Tech course whose catalog description lists **no prerequisites or
corequisites** — 3,929 courses — with the research, thesis, internship and other
activity slots labelled so you can filter them out.

- **Browse and search** the catalog in the browser, filter by subject, course level, or lectures only.
- **Take a quiz** — ten either/or questions, then course recommendations that match your interests.
- **Use the data** — JSON dataset, command-line tool, and local JSON API.

Data source: the [Virginia Tech course catalog](https://catalog.vt.edu) (CourseLeaf
`ribbit` endpoint). Courses whose catalog text contains prerequisite, corequisite, or
enrollment (`Pre: ...`) requirements are excluded.

## Files

| File | What it is |
|---|---|
| `index.html` | Landing page linking everything |
| `browse.html` | Webapp: browse, search, filter, paginate (needs `style.css`, `app.js`, `data.js`) |
| `quiz.html` | Ten-question interest quiz → course recommendations |
| `cli.py` | Command-line interface + local JSON API |
| `build.py` | Re-scrapes the catalog and regenerates `no_prereq_vt_classes.json` + `data.js` |
| `no_prereq_vt_classes.json` | The dataset (also served at the site root) |

## Usage

Open `index.html` in a browser. Everything works from `file://` — no server needed.

### Quiz

The quiz uses the local API when it is running and otherwise falls back to the bundled
`data.js`, so it works both locally and on the hosted site:

```bash
python3 cli.py --serve        # http://127.0.0.1:8765
```

To point the quiz at a different port: `cli.py --serve 9000` then
`quiz.html?api=http://127.0.0.1:9000`.

### CLI

```bash
python3 cli.py --count                        # 3,929 courses
python3 cli.py --count --lecture-only         # 2,075 lectures
python3 cli.py --subjects                     # discover subject codes
python3 cli.py quantum --subject PHYS         # search code, title, description
python3 cli.py --level 4 --lecture-only       # 400-level lectures
python3 cli.py --credits 1 --lecture-only     # one-credit lectures
python3 cli.py --page 2 --per-page 50         # pagination
python3 cli.py --text                         # human-readable output (JSON by default)
```

All filters combine: `--subject`, `--level`, `--credits`, `--lecture-only`, and query terms (AND'd).

### JSON API

```
GET /health
GET /api/courses?q=...&subject=CS&level=4&credits=3&lecture_only=1
```

Returns `{total, matches, courses[]}`. Binds to `127.0.0.1` only; CORS `*`.

### Dataset

```json
{
  "source": "https://catalog.vt.edu (CourseLeaf ribbit endpoint)",
  "generated": "2026-12-10",
  "count": 3929,
  "courses": [
    {
      "code": "AAD 1004",
      "subject": "AAD",
      "number": "1004",
      "title": "Exploring Architecture, Arts, and Design",
      "lecture": true,
      "credits_min": 2,
      "credits_max": 2,
      "description": "..."
    }
  ]
}
```

`lecture` is `false` for activity slots: special/independent/directed study, undergraduate
research, thesis, dissertation, internship, practicum, field study, study abroad,
colloquium, tutorial, co-op, project and report, enrollment.

`credits_min`/`credits_max` are parsed from the catalog's `(3 credits)` / `(1-19 credits)`
notation and are equal for fixed-credit courses. Filtering by N credits keeps courses whose
range contains N, so variable-credit courses stay reachable.

### Rebuild the data

```bash
python3 build.py    # re-scrapes catalog.vt.edu (~150 requests, a few minutes)
```

Writes `no_prereq_vt_classes.json` and `data.js` from the same payload, deduped by
course code, with the `lecture` flag computed by `cli.is_non_lecture`.

## Notes

Not affiliated with Virginia Tech. Course information changes; confirm with the registrar.
