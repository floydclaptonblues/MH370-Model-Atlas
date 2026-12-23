# MH370 Model Atlas

A static research atlas of the project's satellite-measurement, aircraft-performance and ocean-transport experiments. It distinguishes observations, declared assumptions, calculated states, numerical checks and interpretation. Conditional airborne positions are not crash locations, and record counts are not probabilities.

## Reading the Atlas

- `index.html`: a short introduction to the current interpretation, how to read model results, and the remaining questions. Its near-top “A visual demonstration of the model” player animates six already-saved histories, with synchronized time, model height, Mach and fuel readouts, a scrubber, recorded event jumps, and 3D, map and height-profile views.
- `runs.html`: the searchable experiment register. Each entry identifies what was varied, the tested population, execution status, validation scope, limitations and successor. A stopped search, a model-support limit and a flight failing a declared criterion are different outcomes.
- `evidence.html`: verified links to selected Google Drive result collections and files, alongside the reports and tables already published here. Restricted sources are labelled; adding a link does not change its sharing permissions. Located reports are distinguished from full archives, and packages whose exact link has not been located are listed explicitly.
- `experiments.html`: the preserved, detailed experiment record formerly on the Overview. Includes the 24 November lower bound on movement between the 22:41 and 00:11 exchanges, with its use of the 22:41 timing disclosed. Old Overview section bookmarks redirect here.
- `lrc-cruise-climb.html`: the 22 November long-range-cruise (LRC) cruise-climb pilot: 24 configurations of six arrival states and four cruise schedules, the accepted flights they add, their fuel events before the final transmissions, numerical repeats and the advisory G6 outcomes. Its [completed satellite assessment](lrc-cruise-climb.html#satellite-assessment) compares all 42 retained records (41 distinct recipes) with the 22:41 timing and frequency and the 23:14 voice frequency, with prior exposure disclosed and the voice-channel offset unknown.
- `mach076-077.html`: cruise flights at Mach 0.76 and 0.77 (10 December 2026), computed with the catalogue's runner and checks unchanged: 27 accepted flights, their 22:41 comparison, final-transmission states and conditional glide reach. Source: `src/mach076_077_body.html`; data in `data/cruise-mach-076-077/`. The Flight Dynamics Lab shows these flights together with the 108-arrival run.
- `mach080-084.html`: the separate 21 November TASK042 starting-Mach experiment, its ten selected samples, numerical checks, fuel-window sensitivity and assumed starting-state scope. These records are not added to the 108-arrival catalogue.
- `methods.html`: current experimental workflow first, with earlier methods and corrections in a dated, collapsed archive.
- `ai-role.html`: Ryan Hall's account of AI assistance, the decision chain, a dated prompt-and-response example, and the distinction between computation, review and personal assessment. Built from `src/ai_role_body.html` with page-specific reading styles in `ai-role.css`.
- `mewtwo-assessment.html`: MewTwo's conditional off-arc assessment, opened from Ryan's Assessment in its own window. It has no shared header/navigation entry. The map distinguishes a saved recovery/glide, a short surface suffix, coverage depictions and official sonar data. Source: `src/mewtwo_assessment_body.html`; plotting inputs and supporting extracts are recorded in `data/mewtwo-reassessment-20261130/`.
- `flighthistories.html`: the separately identified six-history dossier and its terminal assumptions, plus links to later work.
- `canonical.html`: measurement and source-data scope.
- `night-cloud.html`: half-hourly infrared cloud frames for the night of 7–8 March 2014 from five geostationary satellites, with ERA5 pressure, wind and derived cloud heights; embedded on Canonical Data. Self-contained page; tables, method and scripts in `data/night-cloud/`.
- `crossing-and-endings.html`: where 700 accepted flights cross the 19:41 ring, and where the 221 flights tested through the final transmissions end, against documented and reported search coverage. Built from `src/crossing_endings_body.html`; data in `data/crossing-1941/` and `data/combined-endings/`.
- `archive.html`: attempts, retirement reasons and provenance. Its first entry records the 23 November free-turn continuation to 19:41, which stopped at its reproduction check and produced no flights.
- `about.html`: Ryan Hall's short statement of who he is and what he is offering, in his own words (the same text as the card on his assessment page). Source: `src/about_body.html`. It sits in the About menu group with his assessment and A.I.'s Role.
- `assessment.html`: Ryan's signed interpretation, separate from numerical results.
- `flight-lab.html`: the cruise catalogue (the 108-arrival run of 16 November and the Mach 0.76 and 0.77 run of 10 December, 293 flights), with filters, saved airborne positions, directional search outcomes, fuel and numerical-check scope. The earlier terminal catalogue remains a separately labelled view. See `flight-lab/README.md` for both pinned sources.
- `flight-grid.html`: unified flight grid (preview, 23 December 2026), kept beside the Flight Dynamics Lab. Seven experiments, 6,798 configurations and trials from Mach 0.590 to 0.860, on shared axes (commanded Mach, level at 19:41, latitude at 19:41). Each experiment keeps its own outcome wording and rule; quantities an experiment did not save are shown in labelled "not saved" lanes. Built by `scripts/build_unified_grid.py` from saved tables only; data in `data/unified-grid/`, with the two low-speed tables in `data/low-speed-northern/` and the 523 Mach 0.80–0.84 trials in `data/task042-mach080-084/TRIALS_523.csv`.
- `terminal.html`: terminal responses of the accepted cruise flights at the two final transmissions, with their conditional airborne positions, endings, limits and provenance exception.
- `arc7-demo.html`: illustrative satellite geometry and simplified fuel–mass teaching tool. See `src/arc7_demo_NOTES.md`.
- `drift.html`, `drift2.html`, `drift3.html`, `drift4.html`, `drift5.html`: separate ocean-transport studies and diagnostics, with experiment-specific forcing and limitations. Canonical Data, Drift, Drift Diagnostics and Flight Lab retain their own pages.

Older satellite and flight pages remain available as historical records. Their scoring rules, parameter ranges and closed-task statements must not be treated as the current project's universal policy. Each later experiment's frozen method and final accounting govern its own results.

## Sources and presentation

Source links on the pages point to the public collection `floydclaptonblues/MH370ATLASPUBLICREPO`, which holds unchanged copies of the cited tables and notes, laid out as `<first eight characters of the source revision>/<original path>` with a manifest of SHA-256 hashes. The build scripts for the catalogue, the 22:41 check and the terminal responses form their links from a `PUBLIC_REPO` constant, so a rebuild writes links to the public collection; their `REPO` constant still records the working repository as the origin of the data. Provenance files (`source_manifest.json`, `catalogue.json` and similar) keep the original revision identifiers.

`src/` contains page bodies and selected scripts. `gen.py` combines these with the shared shell and inline historical templates. `data/`, `img/` and `fields/` hold published display assets. The Lab has its own compiled dataset, source manifest and offline download under `flight-lab/`.

`data/research-register.json` and `data/evidence-index.json` are the source metadata for the run register and evidence index. `scripts/build_research_index.py` generates their page bodies; it does not evaluate scientific records. Keep each entry's population, measurement time, exposure and validation scope attached to its numbers. The index is a curated guide, not an exhaustive inventory or a probability ranking.

Shared navigation (`MH.groups` in `common.js`) is a menu bar of seven groups: Start here, Data, Flight, Drift, Record, Archive and About. Each opens a list of its pages; the side tree shows the same groups. Archived chapter pages sit under Archive. Three assessment pages (`claude_assessment.html`, `second_estimate.html`, `mewtwo-assessment.html`) are opened from Ryan's assessment and have no menu entry. Shared navigation provides a collapsible section menu on narrow screens, keyboard focus and a skip link. Tables scroll within their own container. The historical Flight Lab catalogue loads its existing data and application only when its view is selected; the current catalogue remains the default. The loader shares an in-flight request and allows a failed request to be retried.

The Lab displays saved states, not continuously simulated motion. State, time, cursor and variables must refer to the same selected record. Missing fields stay unavailable. Illustrative wind controls and approximate explanatory quantities remain distinct from retained model outputs. The current cruise catalogue contains no 22:41 prediction or residual. Earlier exposure of that measurement is disclosed in the source project; it is not described as a sealed holdout.

The cruise catalogue is compiled from two byte-verified source sets: nine published files of the 108-arrival run pinned to `24655869cf3fe2452615157cf59c1ed3f28c3677` (including the final findings), and five tables of the Mach 0.76 and 0.77 run pinned to `04716386844a438fe103e093a024d8a0cea53bd2`, held in `data/cruise-production-108/sources-mach-076-077/`. Together they give 116 arrivals, 448 configurations and 293 flights; the build asserts each run's own counts (108, 424, 266 and 8, 24, 27) before combining them. Run `python3 scripts/build_cruise_catalogue.py --check` to verify the display export against those saved inputs. This imports results only; it does not integrate, fit or restart a flight. The cruise catalogue itself holds no terminal response; those are a separate import, described next.

The terminal responses of the cruise catalogue (`terminal.html`) are compiled from 17 byte-verified published files pinned to `429c11c4d41d7f26de46aaa71e74cba0cc3b401e`, held in `data/terminal-responses-266/sources/`. `python3 scripts/build_terminal_responses.py` recomputes every displayed count and range from those tables and writes `display.json`; `gen.py` inserts the values into placeholders, each a name in double braces, in the page bodies, and an unknown name stops the build. Run the script with `--check` to verify the source identities and the committed outputs. This imports results only: no flight is computed and nothing is evaluated at 22:41. See `data/terminal-responses-266/README.md`.

## Build

The Overview playback reads `data/mathball-playback/six-histories.json`, extracted from the verified 10 November six-history dossier. The six historical traces remain individually identified and end at their saved engine-fuel-exhaustion events while still airborne. They are not a new flight calculation or a ranking of the later catalogues. `src/mathball_playback.js` controls playback and display interpolation; `src/mathball_scene.js` draws the scene; `mathball-playback.css` contains styles scoped to this player. Height is magnified 40× only in its oblique view. Source checksums, missing-field handling and the 19:41 evaluator boundary are documented in `data/mathball-playback/README.md` and `provenance.json`.

To reproduce the display data from the existing archive, run `python3 scripts/build_mathball_playback.py /path/to/MH370_Flight_Histories_Data.zip`. This reads saved rows and commands only; it does not run a model, predict a satellite value, or alter the dated results. Run `node tests/mathball_playback.cjs` to check display identity, chronology, interpolation, missing values and the UTC date rollover.

The separate starting-Mach publication uses byte-identical saved report, CSV, audit and figure files in `data/task042-mach080-084/`, plus a labelled compact extraction of the comparison record. `python3 scripts/build_task042_mach.py --check` verifies source hashes, reconciles the selected CSV rows and checks the generated table values. Run without `--check` to regenerate its display export before `gen.py`. This reads saved results only; it imports no model and computes no flight. The full run archive is hash-identified rather than duplicated in the site repository.

The LRC pilot publication uses byte-identical saved report, CSV and figure files in `data/lrc-cruise-climb-pilot/`, copied from the private source repository at report commit `be1c59f`. `python3 scripts/build_lrc_pilot.py --check` verifies their hashes against `source_manifest.json` and recomputes every displayed count from the CSVs. Run without `--check` to regenerate `display.json` before `gen.py`. This reads saved results only; it imports no model and computes no flight.

The pilot's separate 22:41 and 23:14 assessment uses saved results in `data/lrc-cruise-climb-assessment/`. `python3 scripts/build_lrc_assessment.py --check` verifies the source identities and recomputes the displayed classifications and ranges. Run without `--check` to regenerate its display export before `gen.py`. This reads saved results only; it does not replay a flight or make a new prediction. The assessment does not change the 266-flight catalogue, apply a fuel-event screen or add a final-transmission or impact result.

From the repository root:

```sh
python3 scripts/build_research_index.py
python3 gen.py
```

Serve the checkout through local HTTP for browser checks; pages that fetch JSON are not adequately tested with `file://`. Check the generated diff before publishing, including source/generated-page consistency, navigation, assets and desktop/mobile controls. No scientific model needs to be run to build this site.

## Preservation

Editorial and interface maintenance must preserve numeric datasets, source identities, scientific acceptance criteria and the signed assessment unless a separate authorized scientific change requires otherwise. Preserve meaningful corrections and superseded results with their dated scope. Do not infer physical exclusion from a model-support stop, a finite search failure or a policy boundary. Distinguish fitted measurements, diagnostics and independent tests, and preserve each experiment's holdout policy.

`directives/` contains historical task briefs and amendments. Those records document their original scope; they are not fresh execution instructions.

