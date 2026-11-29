# Atlas organisation and evidence links — 29 November 2026

## Purpose and scope

This update makes the saved research easier to follow: what each experiment asked, which model family it tested, whether execution finished, which numerical and measurement checks were performed, and where its evidence can be read. It is website maintenance authorised by Ryan Hall. It computes no flight, drift trajectory, replay or satellite prediction and restarts no stopped work.

The editorial base is commit `41cf4c1323c8a815d49818dffc3f8ebc42a31f5a`, including the earlier audit corrections. The site remains in its existing repository and hosting arrangement.

## Reader routes

The Overview is shortened to approximately 750 words, with the current two-branch interpretation first. It explains models, families, runs and candidates in plain language; distinguishes arrival acceptance, cruise acceptance and terminal compatibility; and keeps coordinate times explicit. Conditional aircraft positions do not establish wreck locations.

The former long Overview is preserved as `experiments.html`, with its dated results and sources. Existing Overview section bookmarks redirect to their corresponding Experiment Record sections. Canonical Data, Drift, Drift Diagnostics and Flight Lab remain separate pages.

The new Runs and Models page contains 26 current or major records and 15 earlier experiment entries. Search and category filters expose the question, population and outcome before detailed criteria, numerical-check scope, limits and successor links. The status guide distinguishes a stopped search, an inadequate search design, a model-support stop and a candidate outside a criterion. Counts of arrivals, configurations, distinct flights and terminal responses are not interchangeable.

## Results and access

The new Results and Evidence page links 16 located Google Drive collections and 65 selected files, alongside existing public reports, tables and manifests. The links were obtained from observed Drive metadata. Recent research collections are Restricted; two historical input/replication collections are readable by anyone with the link. This update changes no sharing permission.

The index identifies a located report separately from a full result directory, an uninspected archive or a metadata-only record. Root and ARC1 pagination were completed during discovery, but nested runtime archives and every flight subdirectory were not exhaustively inspected. Four archive hashes were read from stored sidecar records, not independently recomputed from downloaded ZIPs.

The exact Drive packages for the later sealed 89-flight comparison, original saved-state Doppler and frequency-misfit analyses, combined coverage overlay and 266-flight comparison were not located. Existing public summaries and repository copies are linked. The 108-arrival findings and two summary CSVs were found, but its full Drive ledger directory or archive was not. The continuation's older single-step exposure folder is labelled separately and is not substituted for the later sealed comparison.

## Editorial repairs and unresolved scientific joins

The remaining audit wording is corrected: catalogue scope in B2, the original population behind B3's descent range, the half-strength wave result, obsolete continuation/drift language in Crossing and Endings, and the archive's C2 cross-reference.

The 13 November northern-closing family remains separately indexed. Its omission from the combined import is established; scientific ineligibility is not. Likewise, the older coverage overlay remains scoped to its 221 flights and 3,245 states. The later 505 continuation states have not been added by this website update. Related and overlapping populations are identified rather than counted as independent evidence.

## Interface

The shared shell retains the grey/beige, blue-title-bar appearance. Reading text is larger, headings wrap, keyboard focus is visible, tables scroll in their own containers, and a collapsible section menu replaces the long navigation strip on narrow screens. Status meaning is written in text.

The current Flight Lab catalogue remains the default. The historical data and application load only when that catalogue is selected. Concurrent requests share one load, a completed load is reused, switching away during loading is respected, and failures expose a retry action. Existing historical scientific data and application code are unchanged.

## Verification before publication

- All 30 root HTML pages rebuilt from their source bodies.
- Static review checked 652 relative links and assets against the materialised files and base repository tree, including local fragment targets and duplicate IDs; no defects remained.
- Changed/new JavaScript passed syntax checks. Focused loader checks covered initial inactivity, request reuse, data-before-application ordering, switching away, cached reuse and retry.
- Browser review verified Overview layout, run search and category filtering, expanded run details, evidence filtering, the current catalogue and its Mach filter, and legacy Overview bookmark redirection.
- The section menu opened and closed with Escape at a 454-pixel CSS viewport obtained using browser zoom; Overview and Flight Lab had no page-wide horizontal overflow there. This is a narrow-viewport check, not a claim of testing a physical phone or touch device.
- All 11 materialised pre-existing scientific assets matched their base Git blob identities. The 188 other scientific assets were not materialised and are retained unchanged by publication against the base tree. The signed assessment body is byte-identical. Reversing only the new banner and one internal link rewrite reproduces the original Overview body byte for byte.

The current catalogue was available in the preview; the unchanged historical data asset was not materialised locally. Its real loading is checked on the deployed site separately from the local loader lifecycle checks. None of these website checks constitutes scientific revalidation.

## Maintaining the new pages

Edit `data/research-register.json` and `data/evidence-index.json`, run `python3 scripts/build_research_index.py`, then run `python3 gen.py`. These steps render saved metadata only. Keep population, measurement time, exposure, validation scope and access status attached to each result.
