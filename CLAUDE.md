<!-- claude-reflect: learned rules (saved from the band; edit freely) -->
## Learned rules
- Limit all place recommendations and research in this project to India only; exclude destinations outside India.
- Architecture: `clients/` are raw API wrappers, `stages/` are the callers that orchestrate
  them, `pipeline.py` is the CLI. A client docstring saying "the caller has to supply X" is an
  instruction to a stage, not to you.
- Before calling anything missing, blocked or impossible — and before asking the user about it
  — grep `stages/` and `pipeline.py` and read the calling stage end to end. Reading only the
  client produces false blockers. Then say what you read that failed to answer it.
- Never drop a school because its locality was not found. `UnplaceableSchool` in
  `stages/cms.py` is a prompt to go and research the address, not a verdict. The listing page
  a competitor shows is not the only source: the directory's own per-school detail page, the
  UDISE record on `schools.org.in` and CBSE SARAS routinely carry a full postal address when
  the list page carries none. Find the locality and fill the Area column in the Schools tab,
  then rerun. Exclude a school only for a substantive reason, such as being in a different
  city or district, and say which.
- Karnataka district data in old directories predates the Aug 2007 split that created
  Chikkaballapur out of Kolar. Gauribidanur, Gudibanda, Bagepalli, Chikballapur, Sidlaghatta
  and Chintamani are Chikkaballapur taluks now, though postal data still prints "(Kolar)".
  Kolar district proper keeps Kolar, Malur, Bangarpet, Mulbagal, Srinivaspur and KGF.
- Do not ask the user a question the repo already answers. `stages/pick.py` states how schools
  are picked; `stages/selection.py` fixes the count at 8-12 (`MIN_VOL` 100, top up to 8, cap
  12); `stages/cms.py` creates missing schools and resolves their areas. Volumes are the one
  input that must come from the user by hand.
- The pick stage finds 20-25 candidate schools per keyword (`SHORTLIST` in `stages/pick.py`,
  `MAX_SCHOOLS` in `clients/sheet.py` must stay >= it). The user selects 8-12 from them.
- Ensure generated blog admission, fee, parent review, and graph sections are populated with real data; never output empty or placeholder graphs.
- The published blog attributes nothing to anyone. No `Source:` line under a fee table, no
  "according to", no "Ezyschooling says", no "per Careers360" -- and not "Source: Yellow Slate
  research" or "Source: <School> Official Website" either, because naming ourselves or the
  school is still attribution. The word "source" must not appear in the post at all; `qc.py`
  fails a post that contains it. State every figure as plain fact ("The campus has 3,637
  students and 118 teachers") and write any caveat in plain words ("Fees are for 2026-27 and
  include transport"). The school, its board (CBSE, ICSE, CISCE) and government registries may
  be the subject of a sentence, never the authority for a figure, and a third-party directory
  may not be named at all. This applies to the blog only: fact sheets in `data/research/` must
  keep every source URL, because that is the verification trail and the writer needs it to
  judge a figure.
- Every school in a blog gets a photo of its building, and the pipeline goes looking for
  it. The researcher works a ladder and records `IMAGE_URL`: a page it has already fetched
  (`og:image`, hero, About Us), the site's gallery and campus-tour pages, the school's
  Yellow Slate profile, the school's own social media, then at most one search. A browser
  top-up pass picks up every `BLOCKED` or missing one and *looks* at the candidate before
  accepting it. The photo must show the building or campus -- never a ceremony, class group,
  crest or logo; another branch of the same school is an acceptable substitute. Only the
  school's own channels: never a stock photo, a school directory, an aggregator or Google
  Maps, because Yellow Slate re-hosts the file and inherits the copyright problem. The whole
  hunt for one run is capped at 3,000,000 tokens (`IMAGE_BUDGET` in `stages/topup.py`, spent
  as ~48 browser schools); past that the run drops the image group and says what it left
  out. A school with no photo anywhere is a notes.md line and a QC warning, not a failed
  blog -- the user fills those in by hand, and `stages/draft.py` uploads whatever sits in
  `output/<slug>/images/` either way.
- Parent reviews are matched on school name + city, never the area or branch. That is what
  Yellow Slate asked for: parents rate the school, not the branch, and an area in the query
  only hides the listing that carries the ratings. Ratings from another branch of the same
  school in the same city count, with a note in `REVIEWS_BASE`; a different school, or the
  same name in another city, is still the wrong page. Fees, the registry record and the
  campus photo keep the stricter name + locality match.
- Thin data on a school means going broad, for admission process, fees and reviews. Search
  school name + city and take the information from any branch of that school in that city:
  branches differ little, so it applies to this one too. Try the school's own locality first;
  go broad only when that comes back thin. A different school, or the same name in another
  city, is still the wrong page. The fact sheet notes it (`FEES_NOTE`, `REVIEWS_BASE`,
  `GAPS`) so the writer can judge it, but the blog never says it: no "another branch", "sister
  campus", "combined" or "across branches" -- state the figure as plain fact about the school.
  Where branches plainly differ (a fee that varies by campus), pick the figure for this
  school's own campus if one exists; otherwise use the nearest branch's and say nothing.
<!-- end claude-reflect -->
- Run the browser top-up on your own. After `write` and `qc`, run `python pipeline.py topup`
  for the blog and do the browser pass (school-topper agent, then `topup --apply`) for every
  school missing reviews, a readable fee table or a building photo. Never ask the user whether
  to run it. Rebuild `blog.docx` afterwards, then ask only the draft-or-changes question.
- Verifying a school in the CRM includes its Google Maps link: fill the `Google Maps URL`
  field on `/manage-school/<id>/basic` as `https://maps.google.com/?cid=<number>`, taken from
  the school's own place on Google Maps (the second hex after `!1s` in the place URL, converted
  with `BigInt`, never by hand). Match name and locality. If Maps has no clear match, leave the
  field empty and say which school.
