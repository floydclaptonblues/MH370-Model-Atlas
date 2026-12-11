"""Render the Atlas run register and evidence index from reviewed metadata.

This builds presentation HTML only. It does not import a scientific engine,
open observations, change a result, or alter Drive permissions.
"""
from pathlib import Path
from html import escape
import json
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]

def e(value):
    return escape(str(value), quote=True)

def a(url, label):
    return f'<a href="{e(url)}">{e(label)}</a>'

PAGE_NAMES = {
    'flight-lab.html': 'Flight Lab', 'terminal.html': 'Terminal responses',
    'check2241.html': '22:41 comparison', 'lrc-cruise-climb.html': 'LRC pilot and comparison',
    'mach076-077.html': 'Mach 0.76 and 0.77 flights', 'mach080-084.html': 'Starting-Mach study', 'archive.html': 'Archive of attempts',
    'crossing-and-endings.html': 'Crossing and endings', 'statements.html': 'Statements and scope',
    'drift5.html': 'Dense arc and wave results', 'drift4.html': 'Four-year drift record',
    'drift2.html': 'Drift Diagnostics', 'experiments.html': 'Dated experiment record'
}

def source_label(url):
    parsed = urlsplit(url)
    if parsed.netloc.endswith('google.com'):
        return 'Drive source · access required'
    if 'github.com' in parsed.netloc:
        return 'Pinned source report · repository access may be required'
    if parsed.path in PAGE_NAMES:
        return PAGE_NAMES[parsed.path] + (f' · {parsed.fragment.upper()}' if parsed.fragment else '')
    return unquote(parsed.path.rsplit('/', 1)[-1]).replace('_', ' ')

def controls(label, categories):
    options = ''.join(f'<option value="{e(c)}">{e(c)}</option>' for c in categories)
    return f'''<form class="research-filters" data-research-filters role="search" aria-label="Filter {label}">
<label>Search {label}<input type="search" name="query" placeholder="Run name, model, result or keyword" autocomplete="off"></label>
<label>Show<select name="category"><option value="">All sections</option>{options}</select></label>
<button type="reset">Clear filters</button><p class="filter-count" role="status" aria-live="polite" data-filter-count></p>
</form><p class="note" data-filter-empty hidden>No records match these filters. Clear the filters to see all records.</p>'''

STATUS = {
    'completed_scope': 'Completed within scope',
    'stopped_before_production': 'Stopped before production',
    'invalid_search_design': 'Stopped: search design inadequate',
    'stopped_incomplete': 'Stopped / incomplete',
    'not_run': 'Not run'
}

DRIVE_RUNS = {
    'solved-course': ['solved_course'], 'continuation-74': ['continuation_74'],
    'cruise-108': ['cruise_production_108_report'], 'tier2-terminal': ['tier2_final_transmissions'],
    'single-course': ['closing_runs'], 'broad-sweep': ['closing_runs'],
    'coarse-grid': ['older_grid'], 'arc1-free-turn': ['arc1_historical'],
    'drift-production': ['drift_inversion'], 'drift-step': ['drift_timestep'],
    'drift-dense': ['dense_arc'], 'wave-comparison': ['stokes_comparison'],
    'wave-drift': ['explicit_wave'], 'check-89': ['check_89_recovered'],
    'check-266': ['check_266_stage_b_recovered'], 'doppler-states': ['doppler_recovered'],
    'frequency-surface': ['frequency_surface_recovered']
}

def build_runs(data):
    entries = data['entries']
    by_id = {x['id']: x for x in entries}
    categories = list(dict.fromkeys(x['category'] for x in entries)) + ['Earlier experiments']
    parts = ['''<p class="ix-eyebrow">Research register · Reviewed 29 November 2026</p>
<h1>Runs and models</h1>
<p class="lead">Find the question an experiment asked, the flight or debris family it tested, and what its saved result establishes.</p>
<p>A completed run can return no candidate. A flight can meet cruise criteria without an eligible terminal response. A numerical repeat can agree while a physical assumption remains uncertain. This register keeps execution, numerical checks and measurement criteria separate.</p>
<p>Start with the <a href="statements.html#t1">current synthesis</a>, inspect <a href="evidence.html">reports and result folders</a>, or read the <a href="#status-guide">status guide</a>. Dates identify the original studies; this register does not imply that any stopped computation has restarted.</p>
<div class="note">Counts name different objects: starting arrivals, configurations, trial flights, distinct accepted histories and terminal responses. The 90-flight terminal study and the later 130-flight test overlap. Related records and repeated responses must not be added as independent evidence.</div>''', controls('runs', categories)]
    for x in entries:
        collection_sources = {'evidence.html#' + key: 'Reviewed result collection · access labelled' for key in DRIVE_RUNS.get(x['id'], [])}
        source_urls = dict.fromkeys(x.get('evidence', []) + list(collection_sources))
        sources = [a(u, collection_sources.get(u, source_label(u))) for u in source_urls]
        successors = [a('#' + ident, by_id[ident]['title']) for ident in x.get('successor', []) if ident in by_id]
        status = STATUS.get(x.get('execution_status'), 'See execution record')
        parts.append(f'''<article class="card research-entry" id="{e(x['id'])}" data-research-entry data-category="{e(x['category'])}">
<p class="entry-kicker">{e(x['category'])} · <span class="record-label">{e(status)}</span></p>
<h2>{e(x['title'])}</h2><p><b>Question.</b> {e(x['question'])}</p>
<p><b>Population.</b> {e(x['population'])}</p><p><b>Recorded outcome.</b> {e(x['outcome'])}</p>
<details><summary>Model, criteria, checks and sources</summary><dl class="record-fields">
<dt>Run identity</dt><dd>{e(x.get('run_id') or x['title'])}</dd>
<dt>What varied</dt><dd>{e(x['varied'])}</dd>
<dt>Execution</dt><dd>{e(x['execution'])}</dd>
<dt>Numerical checks</dt><dd>{e(x['numerical_checks'])}</dd>
<dt>Criteria used</dt><dd>{e(x['acceptance_rule'])}</dd>
<dt>Interpretation limit</dt><dd>{e(x['limits'])}</dd>
<dt>Evidence</dt><dd class="source-links">{' · '.join(sources)}</dd>
<dt>Later or related work</dt><dd>{' · '.join(successors) if successors else 'No single successor is assigned; use the linked evidence and current synthesis.'}</dd>
</dl></details></article>''')
    parts.append('<h2 class="section" id="earlier-experiments">Earlier experiments in the published record</h2><p>These entries retain the outcome and scope of their dated source. They are historical experiments, not additional members of the current flight catalogues.</p>')
    for i, x in enumerate(data.get('earlier_experiments', []), 1):
        links = ' · '.join(a(u, source_label(u)) for u in x.get('evidence', []))
        parts.append(f'''<article class="card research-entry" id="earlier-{i}" data-research-entry data-category="Earlier experiments">
<p class="entry-kicker">Earlier experiments · Historical record</p><h2>{e(x['run_id'].replace('_', ' '))}</h2>
<p>{e(x['description'])}</p><details><summary>Recorded outcome and source</summary><p>{e(x['outcome'])}</p><p><b>Scope.</b> {e(x['limits'])}</p><p>{links}</p></details></article>''')
    parts.append('''<section class="card" id="status-guide"><h2>How to read a status</h2>
<div class="scroll"><table><thead><tr><th>Label</th><th>What it establishes</th></tr></thead><tbody>
<tr><th>Completed within scope</th><td>The declared cases were processed under their recorded stopping rules. Read the outcome separately.</td></tr>
<tr><th>Stopped / incomplete</th><td>Some cases were settled and preserved; remaining cases were not reached.</td></tr>
<tr><th>Stopped before production</th><td>Qualification or reproduction did not permit the intended production run. That supplies no result for its planned population.</td></tr>
<tr><th>Search design inadequate</th><td>The search could not answer its intended question, for example because grid spacing skipped a narrow acceptance band.</td></tr>
<tr><th>Not run</th><td>A design exists, but the stated production calculation has no result.</td></tr>
<tr><th>Candidate outside a criterion</th><td>A computed candidate missed the named declared rule. Its numerical residual and margin should remain visible.</td></tr>
<tr><th>Model-support stop</th><td>The calculation reached a performance, weather or numerical support boundary. This is not automatically an impact or physical impossibility.</td></tr>
<tr><th>Numerical check passed</th><td>Specified repeat calculations agreed to their tolerances. This does not measure real-world positional accuracy or establish independence.</td></tr>
<tr><th>Compatible terminal response</th><td>A specified continuation meets the final-transmission rule. The parent flight, response and endpoint type must remain attached.</td></tr>
</tbody></table></div></section>
<p class="sub">This register indexes the published Atlas studies and the result collections located for this update. It is not an enumeration of every trial stored inside every runtime archive. <a href="data/research-register.json">Download the register metadata (JSON)</a>.</p>''')
    return '\n'.join(parts)

PUBLISHED = [
    ('published-cruise', '108-arrival cruise production', [('flight-lab.html','Browse saved flights'),('data/cruise-production-108/sources/FINDINGS.md','Findings'),('data/cruise-production-108/sources/PROD_CONFIGURATIONS.csv','424 configurations'),('data/cruise-production-108/sources/PROD_DIRECTIONS.csv','848 directional searches'),('data/cruise-production-108/sources/PROD_SOLUTIONS.csv','Returned records'),('data/cruise-production-108/sources/PROD_NUMERICAL_CHECKS.csv','Numerical checks'),('data/cruise-production-108/source_manifest.json','Source identities')]),
    ('published-terminal', 'Terminal responses of the cruise catalogue', [('terminal.html','Read the result and provenance exception'),('data/terminal-responses-266/sources/FINDINGS.md','Findings'),('data/terminal-responses-266/sources/METHOD.md','Method'),('data/terminal-responses-266/source_manifest.json','Source-file index and hashes')]),
    ('published-check266', '266-flight 22:41 comparison', [('check2241.html','Read the comparison'),('data/check-2241-266/sources/FINDINGS.md','Findings'),('data/check-2241-266/source_manifest.json','Sealed-stage source index'),('data/check-2241-266/validation.json','Published import validation')]),
    ('published-lrc', 'Long-range-cruise pilot and satellite comparison', [('lrc-cruise-climb.html','Read both stages'),('data/lrc-cruise-climb-pilot/REPORT.md','Pilot report'),('data/lrc-cruise-climb-pilot/pilot_accepted_flights.csv','Pilot flight records'),('data/lrc-cruise-climb-pilot/source_manifest.json','Pilot source identities'),('data/lrc-cruise-climb-assessment/README.md','Satellite comparison scope'),('data/lrc-cruise-climb-assessment/source_manifest.json','Comparison source identities')]),
    ('published-mach', 'Separate starting-Mach 0.80–0.84 study', [('mach080-084.html','Read the study'),('data/task042-mach080-084/RESULTS.md','Results report'),('data/task042-mach080-084/RESULTS.csv','Selected recipes'),('data/task042-mach080-084/source_manifest.json','Source identities')]),
    ('published-coverage', 'Combined endings and coverage overlay', [('crossing-and-endings.html#coverage','Read coverage scope'),('data/combined-endings/REPORT.md','Report'),('data/combined-endings/METHOD.md','Declared method')]),
    ('published-later', 'Later analyses with a published summary', [('statements.html#b10','355-flight 22:41 summary, including the later 89'),('statements.html#b7','Saved-state Doppler analysis'),('statements.html#b8','Four-contact frequency comparison'),('statements.html#b11','Fuel-scaling analysis')])
]

TITLES = {
    'solved_course':'Solved-course 19:41 arrivals', 'continuation_74':'74-arrival continuation',
    'continuation_2241_prior':'Earlier single-step 22:41 exposure', 'closing_runs':'Closing-run checkpoints and omission records',
    'tier2_final_transmissions':'130-flight final-transmission test', 'drift_inversion':'Basin-wide drift inversion',
    'drift_timestep':'Drift time-step comparison', 'dense_arc':'Dense arc releases',
    'stokes_comparison':'ERA5 wave-drift comparison', 'explicit_wave':'Explicit-wave sensitivity runs',
    'older_grid':'Earlier coarse grid and preserved outputs', 'terminal_candidates_30_33p5':'Terminal candidate extraction: 30–33.5°S',
    'arc1_historical':'ARC1 qualification and stop records', 'ocean_transport_public':'Ocean-current input files',
    'replication_2025':'Earlier 2025 replication pack', 'cruise_production_108_report':'108-arrival saved findings in Drive',
    'check_89_recovered':'89-flight full/half-step 22:41 comparison',
    'doppler_recovered':'Original saved-state Doppler analysis',
    'frequency_surface_recovered':'Original four-contact frequency-misfit surface',
    'check_266_stage_b_recovered':'266-flight 22:41 Stage B delivery'
}

def build_evidence(data):
    parts = ['''<p class="ix-eyebrow">Evidence index · Links and access checked 29 November 2026</p>
<h1>Results and evidence</h1>
<p class="lead">Open the reports behind a result, inspect its tables, and download reviewed result packages.</p>
<p>The new Google Drive result copies are shared for anyone with the link to read. They cover the selected evidence files indexed here, plus four recovered result packages. Original working folders and sealed source archives remain private.</p>
<p>Some public copies omit identifying computer paths, raw satellite observations, absolute signal predictions or private runtime inputs. Every changed copy is labelled, with separate source and public checksums. Read the release notes before using a package for reproduction; a public derivative is not the original sealed artifact.</p>
<p>The <a href="runs.html">run register</a> explains execution and scientific scope. A preserved checkpoint or unexecuted notebook does not establish that a planned run completed. Publication review did not rerun a scientific model or change a result decision.</p>
<nav class="page-jumps" aria-label="Evidence sections"><a href="#published">Site copies</a> · <a href="#drive-results">Public result collections</a> · <a href="#release-scope">Release scope</a> · <a href="#unlocated">Packages still unlocated</a></nav>''']
    release = data.get('public_release', {})
    release_root = release.get('root_url') or release.get('root_folder_url')
    if release_root:
        release_links = [a(release_root, 'Open the reviewed Google Drive collection'), a('data/public-release-manifest.json', 'File identities, checksums and changes (JSON)')]
        if release.get('release_readme_url'):
            release_links.append(a(release['release_readme_url'], 'Read the release notes'))
        release_scope = release.get('scope') or '67 reviewed evidence files: 63 previously indexed files and four recovered packages. Three publication documents accompany them. The original working folders and unlisted files remain outside this release.'
        parts.append('<div class="note" id="release-scope"><b>Public results.</b> ' + ' · '.join(release_links) + '<p>' + e(release_scope) + '</p></div>')
    parts.append('<h2 class="section" id="published">Reports, tables and source identities served with this site</h2>')
    for ident, title, files in PUBLISHED:
        parts.append(f'<section class="card" id="{ident}"><h2>{e(title)}</h2><p class="source-links">'+ ' · '.join(a(u,l) for u,l in files) + '</p></section>')
    parts.append('<h2 class="section" id="drive-results">Public result collections and existing shared inputs</h2>')
    parts.append(controls('collections', ['Reviewed result copies', 'Existing shared collections']))
    for x in data['entries']:
        access = x['access']
        category = 'Reviewed result copies' if x.get('public_release') else 'Existing shared collections'
        title = TITLES.get(x['key'], x['name'])
        folder_links = []
        for key, label in [('results_folder_url','Reports and results folder'),('folder_url','Public result collection' if x.get('public_release') else 'Shared collection'),('run_folder_url','Run folder')]:
            if x.get(key) and x[key] not in [u for u,_ in folder_links]:
                folder_links.append((x[key],label))
        file_rows=''.join(f'<tr><td>{a(f["url"],f["name"])}</td><td>{e(f.get("mime_type","Saved file"))}</td><td>{e(f.get("access",access))}</td><td>{e(f.get("release_note", "Existing shared source; not part of this release review."))}</td></tr>' for f in x.get('files',[]))
        notes=''.join(f'<li>{e(n)}</li>' for n in x.get('notes',[]) if not n.startswith('Direct reports listing'))
        digest_label = 'Public archive SHA-256' if x.get('public_release') else 'Stored archive SHA-256'
        digest=(f'<p><b>{digest_label}</b><br><code class="checksum">{e(x["sha256"])}</code></p><p class="sub">{e(x.get("sha256_basis","Read from the saved checksum record; not recomputed during this website update."))}</p>') if x.get('sha256') else ''
        parts.append(f'''<article class="card research-entry" id="{e(x['key'])}" data-research-entry data-category="{e(category)}">
<p class="entry-kicker">Google Drive · <span class="record-label">{e(access)}</span></p><h2>{e(title)}</h2>
<p>{e(x['purpose'])}</p><p><b>Scope.</b> {e(x['scope'])}</p><p><b>Record status.</b> {e(x['status'])}</p>
<p class="source-links">{' · '.join(a(u,l) for u,l in folder_links)}</p>
<details><summary>Reports, tables, archives and provenance</summary><p class="sub">Collection identity: <code>{e(x['name'])}</code></p>
{('<div class="scroll"><table><thead><tr><th>Selected file</th><th>Format</th><th>Access</th><th>Public-copy scope</th></tr></thead><tbody>'+file_rows+'</tbody></table></div>') if file_rows else '<p>Use the collection link for its scope note and related result links. No additional original working files are implied by this listing.</p>'}
{digest}{('<ul>'+notes+'</ul>') if notes else ''}</details></article>''')
    parts.append('<section class="card" id="unlocated"><h2>Packages still unlocated</h2><ul>' + ''.join(f'<li><b>{e(x["name"])}.</b> {e(x["scope"])}</li>' for x in data.get('not_located', [])) + '''</ul>
<p>The four recovered packages are now identified above. The <a href="#check_266_stage_b_recovered">266-flight packet</a> is a Stage B delivery with supporting Stage A records; it is not the full original runtime or the 108-arrival flight ledger. The <a href="#continuation_2241_prior">earlier single-step exposure</a> remains separate from the later <a href="#check_89_recovered">89-flight full/half-step completion</a>.</p>
<p>The release review covers the selected files and their archive contents, not every private working folder or every historical flight. The older shared input collections have their own access and review scope. A package not located here may still exist elsewhere.</p>
</section><p class="sub"><a href="data/evidence-index.json">Download the evidence-link metadata (JSON)</a>. Original source hashes identify the preserved private bytes. Public hashes identify the downloadable release bytes. No scientific computation was restarted for this publication.</p>''')
    return '\n'.join(parts)

def main():
    runs=json.loads((ROOT/'data/research-register.json').read_text())
    evidence=json.loads((ROOT/'data/evidence-index.json').read_text())
    (ROOT/'src/runs_body.html').write_text(build_runs(runs))
    (ROOT/'src/evidence_body.html').write_text(build_evidence(evidence))
    print(f'Rendered {len(runs["entries"])} current/major and {len(runs["earlier_experiments"])} earlier experiment records; {len(evidence["entries"])} Drive collections.')

if __name__=='__main__':
    main()
