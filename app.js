const SUBJECT_NAMES = {"ASPT": "Alliance for Social, Political, Ethical & Cultural Thought (ASPECT)", "GRAD": "Graduate School (Interdisciplinary)", "MED": "School of Medicine (VTCSOM)", "ACIS": "Accounting & Information Systems", "ADV": "Advertising", "AOE": "Aerospace and Ocean Engineering", "AFST": "Africana Studies", "ALCE": "Agr, Leadership, & Comm. Ed.", "AAEC": "Agricultural and Applied Econo", "ALS": "Agriculture and Life Sciences", "AT": "Agriculutral Technology", "AINS": "American Indian Studies", "APSC": "Animal and Poultry Sciences", "APS": "Appalachian Studies", "AHRM": "Apparel, Housing, & Resour Mgt", "ARBC": "Arabic", "ARCH": "Architecture", "AAD": "Architecture, Arts, and Design", "ART": "Art and Art History", "BDS": "Behavioral Decision Science", "BCHM": "Biochemistry", "BIOL": "Biological Sciences", "BSE": "Biological Systems Engineering", "BMVS": "Biomed & Veterinary Sciences", "BMSP": "Biomed Sci & Pathobiology", "BMES": "Biomedical Engr & Sciences", "BC": "Building Construction", "BUS": "Business", "BIT": "Business Information Tech", "EDCT": "Career and Technical Education", "CHE": "Chemical Engineering", "CHEM": "Chemistry", "CHN": "Chinese", "CINE": "Cinema", "CEE": "Civil and Environmental Engineering", "CLA": "Classics", "COS": "College of Science", "COMM": "Communication", "CMST": "Communication Studies", "CMDA": "Comp Modeling & Data Analytics", "CS": "Computer Science", "CEM": "Construction Engineering & Mgt", "CONS": "Consumer Studies", "CEP": "Cooperative Education Program", "CRIM": "Criminology", "CSES": "Crop and Soil Environmental Science", "DASC": "Dairy Science", "DANC": "Dance", "ECON": "Economics", "EDCO": "Education, Counseling", "EDCI": "Education, Curriculum and Instruction", "EDEP": "Educational Psychology", "ECE": "Electrical & Computer Engineering", "ENGR": "Engineering", "ENGE": "Engineering Education", "ESM": "Engineering Science and Mechanics", "ENGL": "English", "ENT": "Entomology", "ENSC": "Environmental Science", "FCS": "Family and Consumer Science", "FMD": "Fashion Merchandising & Design", "FIN": "Finance, Insurance, and Business", "FNAD": "Financial Aid", "FA": "Fine Arts", "FIW": "Fish and Wildlife Sciences", "FST": "Food Science and Technology", "FL": "Foreign Language", "FREC": "Forest Resources & Environmental Conservation", "VT": "Free Elective", "FR": "French", "GEOG": "Geography", "GEOS": "Geosciences", "GER": "German", "GR": "Greek", "HEB": "Hebrew", "HIST": "History", "HORT": "Horticulture", "HTM": "Hospitality and Tourism Management", "HD": "Human Development", "HNFE": "Human Nutrition, Foods, and Exercise", "HUM": "Humanities", "NDIG": "Indigenous Studies", "ISE": "Industrial and Systems Engineering", "IDS": "Industrial Design", "EDIT": "Instructional Design & Tech", "ISC": "Integrated Science", "ITDS": "Interior Design", "IS": "International Studies", "ITAL": "Italian", "JPN": "Japanese", "JMC": "Journalism and Mass Communication", "JUD": "Judaic Studies", "LAR": "Landscape Architecture", "LAT": "Latin", "LDRS": "Leadership Studies", "LAHS": "Liberal Arts and Human Science", "MGT": "Management", "MKTG": "Marketing", "MSE": "Materials Science and Engineering", "MATH": "Mathematics", "ME": "Mechanical Engineering", "MTRG": "Meteorology", "MN": "Military Navy", "MS": "Military Sciences (AROTC)", "AS": "Military, Aerospace Studies", "MINE": "Mining and Minerals Engineerin", "MUS": "Music", "NANO": "Nanoscience", "NR": "Natural Resources", "NEUR": "Neuroscience", "NSEG": "Nuclear Science & Engineering", "PSVP": "Peace Studies", "PHIL": "Philosophy", "PPE": "Philosophy, Politics, and Econ", "PHYS": "Physics", "PPWS": "Plant Pathology, Physiology, and Weed Science", "PSCI": "Political Science", "PHS": "Population Health Sciences", "PORT": "Portuguese", "PM": "Property Management", "PSYC": "Psychology", "PR": "Public Relations", "REAL": "Real Estate", "RLCL": "Religion and Culture", "RED": "Residential Environment & Design", "RUS": "Russian", "SPES": "School of Plant & Environmental Science", "SPIA": "School of Pub & International Affairs", "STS": "Science Technology Studies", "STL": "Science, Technology, & Law", "SOC": "Sociology", "SPAN": "Spanish", "STAT": "Statistics", "SUMA": "Summer Academy", "SBIO": "Sustainable Biomaterials", "SYSB": "Systems Biology", "EDTE": "Technology Education", "TA": "Theatre and Cinema", "TBMH": "Trans Biol Medicine & Health", "UNIV": "University Course Series", "UH": "University Honors Program", "REG": "University Registrar", "UAP": "Urban Affairs and Planning", "WATR": "Water", "WGS": "Women's and Gender Studies"};
const courses = DATA.courses;
const $ = id => document.getElementById(id);
const list = $('list'), search = $('search'), subjectSel = $('subject'), hideNT = $('hideNonTrad'), perPageSel = $('perPage');
const levelBox = $('levelBox'), levelOpts = $('levelOpts'), levelLbl = $('levelLbl');
const creditsBox = $('creditsBox'), creditsOpts = $('creditsOpts'), creditsLbl = $('creditsLbl');
const majorsBox = $('majorsBox'), majorsOpts = $('majorsOpts'), majorsLbl = $('majorsLbl');
const modalityBox = $('modalityBox'), modalityOpts = $('modalityOpts'), modalityLbl = $('modalityLbl');
const MAJORS_FILTERS = [
  ['open', 'Open to all majors'],
  ['except', 'Excludes some majors'],
  ['only', 'Specific majors only'],
  ['none', 'No data (not offered)'],
];
const majorBucket = c => c.major_policy || 'none';

const MODALITY_FILTERS = [
  ['in_person', 'In person'],
  ['hybrid', 'Hybrid'],
  ['online_sync', 'Online (live)'],
  ['online_async', 'Online (any time)'],
  ['none', 'No data'],
];
const MODALITY_LABELS = Object.fromEntries(MODALITY_FILTERS);
const modalityBucket = c => (c.modalities && c.modalities.length) ? c.modalities : ['none'];

// Non-traditional "courses": activity slots rather than taught classes.
const NONTRAD = /\bstudy abroad\b|\btravel abroad\b|\bstudy tour\b|\b(indepdendent|independent|directed|individual|special)\s+(study|studies|research|reading)\b|\b(undergraduate|graduate|doctoral)\s+research\b|\bresearch\s+(and|project|experience)\b|^research$|\bthesis\b|\bdissertation\b|\binternship\b|\bpracticum\b|\bfield\s+(study|studies|work|experience)\b|\bcolloquium\b|\btutorial\b|\bco-op\b|\bcooperative\s+education\b|\bproject\s+and\s+report\b|\benrollment\b/i;
const isNonTrad = c => NONTRAD.test(c.title) && !/\bnon-?thesis\b/i.test(c.title);

// populate subject dropdown
const subjects = [...new Set(courses.map(c => c.subject))].sort();
for (const s of subjects) {
  const o = document.createElement('option');
  o.value = s;
  o.textContent = SUBJECT_NAMES[s] ? s + ' \u2014 ' + SUBJECT_NAMES[s] : s;
  subjectSel.appendChild(o);
}
// populate level checkboxes (first digit of course number = level)
const levels = [...new Set(courses.map(c => c.number[0]))].sort();
for (const lv of levels) {
  levelOpts.appendChild(checkbox(lv, /^[0-9]$/.test(lv) ? lv + '000-level' : lv));
}
// populate credit checkboxes from the values the data actually offers
const creditValues = [...new Set(courses.flatMap(c => [c.credits_min, c.credits_max]))]
  .filter(v => v != null && v <= 6).sort((a, b) => a - b);
for (const v of creditValues) {
  creditsOpts.appendChild(checkbox(v, v === 1 ? '1 credit' : v + ' credits'));
}
// populate major-policy checkboxes, with counts so the coverage is visible
const majorCounts = {};
for (const c of courses) majorCounts[majorBucket(c)] = (majorCounts[majorBucket(c)] || 0) + 1;
for (const [value, label] of MAJORS_FILTERS) {
  majorsOpts.appendChild(checkbox(value, `${label} (${majorCounts[value] || 0})`));
}
// populate format checkboxes (a course with several formats counts in each)
const modalityCounts = {};
for (const c of courses) for (const m of modalityBucket(c)) modalityCounts[m] = (modalityCounts[m] || 0) + 1;
for (const [value, label] of MODALITY_FILTERS) {
  modalityOpts.appendChild(checkbox(value, `${label} (${modalityCounts[value] || 0})`));
}
$('foot').textContent = `Source: ${DATA.source} · generated ${DATA.generated} · ${DATA.count} courses with no prerequisites/corequisites.`;

const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const hl = (s, q) => q ? esc(s).replace(new RegExp('(' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi'), '<mark>$1</mark>') : esc(s);

// "3 cr" / "1-19 cr" — courses offered for a range of credits can be taken at any of them.
const creditsLabel = c => {
  const lo = c.credits_min, hi = c.credits_max;
  if (lo == null) return '';
  return (lo === hi ? lo : lo + '\u2013' + hi) + ' cr';
};

// Who the course is open to, per VT Banner; empty when the course was not offered.
const majorLabel = c => {
  const codes = (c.major_codes || []).join(', ');
  if (c.major_policy === 'open') return 'all majors';
  if (c.major_policy === 'except') return 'not for ' + codes;
  if (c.major_policy === 'only') return codes + ' only';
  return '';
};

// "in person + online" — a course may run sections in more than one format.
const modalityLabel = c => (c.modalities || []).map(m => MODALITY_LABELS[m] || m).join(' + ');

let page = 0;

// A labelled checkbox for one filter value.
function checkbox(value, label) {
  const wrap = document.createElement('label');
  wrap.className = 'opt';
  const input = document.createElement('input');
  input.type = 'checkbox';
  input.value = value;
  wrap.appendChild(input);
  wrap.appendChild(document.createTextNode(label));
  return wrap;
}

// Selected values of a checkbox group; empty array = no restriction.
const picked = box => [...box.querySelectorAll('input')].filter(i => i.checked).map(i => i.value);
const summarize = values => values.length ? values.join(', ') : 'any';

function render() {
  const perPage = +perPageSel.value;
  const q = search.value.trim().toLowerCase();
  const subj = subjectSel.value;
  const lvls = picked(levelOpts);
  const creds = picked(creditsOpts).map(Number);
  const mjs = picked(majorsOpts);
  const fmts = picked(modalityOpts);
  const matches = [];
  for (const c of courses) {
    if (subj && c.subject !== subj) continue;
    if (lvls.length && !lvls.includes(c.number[0])) continue;
    if (creds.length && !(c.credits_min != null && creds.some(n => c.credits_min <= n && n <= c.credits_max))) continue;
    if (mjs.length && !mjs.includes(majorBucket(c))) continue;
    if (fmts.length && !modalityBucket(c).some(m => fmts.includes(m))) continue;
    if (hideNT.checked && isNonTrad(c)) continue;
    if (q && !(c.code.toLowerCase().includes(q) || c.title.toLowerCase().includes(q) || c.description.toLowerCase().includes(q))) continue;
    matches.push(c);
  }
  const pages = Math.max(1, Math.ceil(matches.length / perPage));
  if (page > pages - 1) page = pages - 1;
  const slice = matches.slice(page * perPage, (page + 1) * perPage);
  const out = slice.map(c => `<div class="card">
        <div class="card-head" onclick="this.parentNode.classList.toggle('open')">
          <span class="code">${hl(c.code, q)}</span>
          <span class="title">${hl(c.title, q)}</span>
          <span class="credits">${creditsLabel(c)}</span>
          <span class="credits">${esc(majorLabel(c))}</span>
          <span class="credits">${esc(modalityLabel(c))}</span>
          <span class="chev">&#9654;</span>
        </div>
        <div class="desc">${hl(c.description, q)}</div>
      </div>`);
  list.innerHTML = out.length ? out.join('') : '<div class="empty">No courses match.</div>';
  const nav = pages > 1
    ? `<button class="prev" ${page === 0 ? 'disabled' : ''}>&#8249; Prev</button><span>Page ${page + 1} of ${pages}</span><button class="next" ${page === pages - 1 ? 'disabled' : ''}>Next &#8250;</button>`
    : '';
  for (const el of [$('pager'), $('pager2')]) {
    el.innerHTML = nav;
    el.querySelector('.prev')?.addEventListener('click', () => { if (page > 0) { page--; render(); window.scrollTo(0, 0); } });
    el.querySelector('.next')?.addEventListener('click', () => { if (page < pages - 1) { page++; render(); window.scrollTo(0, 0); } });
  }
  $('meta').textContent = matches.length + (matches.length === 1 ? ' course' : ' courses');
  levelLbl.textContent = summarize(lvls);
  creditsLbl.textContent = summarize(creds);
  majorsLbl.textContent = summarize(mjs.map(v => (MAJORS_FILTERS.find(f => f[0] === v) || [v])[1].toLowerCase()));
  modalityLbl.textContent = summarize(fmts.map(v => (MODALITY_FILTERS.find(f => f[0] === v) || [v])[1].toLowerCase()));
}

search.addEventListener('input', () => { page = 0; render(); });
subjectSel.addEventListener('change', () => { page = 0; render(); });
for (const box of [levelOpts, creditsOpts, majorsOpts, modalityOpts]) {
  box.addEventListener('change', () => { page = 0; render(); });
}
// close an open filter menu when clicking anywhere else
for (const box of [levelBox, creditsBox, majorsBox, modalityBox]) {
  box.addEventListener('toggle', () => {
    if (box.open) for (const other of [levelBox, creditsBox, majorsBox, modalityBox]) if (other !== box) other.open = false;
  });
}
document.addEventListener('click', e => {
  for (const box of [levelBox, creditsBox, majorsBox, modalityBox]) if (box.open && !box.contains(e.target)) box.open = false;
});
hideNT.addEventListener('change', () => { page = 0; render(); });
perPageSel.addEventListener('change', () => { page = 0; render(); });
render();
