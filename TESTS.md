# AI RMD Deadline Checker — live tests

Workflow `Rmd30`, active=1, 16 elements (15
functional nodes + README sticky note), Daily Schedule
(07:00, labelled demo roster) + roster webhook
POST `/rmd-deadline-checker` (tested on localhost
`http://localhost:5678/webhook/rmd-deadline-checker`).
Built Wed 2026-12-30 morning per preview sent yesterday
29 Dec 12:56 PST (silence = build, Fahad's standing
order); NOT published to LinkedIn/GitHub — tonight's
21:00 PST run does that (repo
`ai-rmd-deadline-checker`, DM "RMD", single wide
screenshot).
DB backup:
`~/workspace/n8n-stack/database.sqlite.bak-2026-12-30-rmd`
(consistent sqlite backup of the live
`~/.n8n/database.sqlite` taken before import).
Import method: `~/workspace/n8n/node_modules/.bin/n8n
import:workflow --input=rmd.json` with
`N8N_USER_FOLDER=/home/hatch` (CLI deactivated it —
known issue; plain `n8n` is NOT on PATH, use the local
binary full path), then
`n8n publish:workflow --id=Rmd30`; active=1 and
webhook_entity row (rmd-deadline-checker POST)
verified in DB after ~15s registration lag. Stack at
session start: localhost HTTP 200, public tunnel
HTTP 200 (no repair needed); public webhook not tested
in the morning session — the 20:15 PST prep run must
re-check it. Merge Clients has 6 separate inputs
(SHORTFALL / MET / FIRST_RMD / NOT_DUE / UNKNOWN /
fallback) and Merge Results 2 (AI branch /
deterministic) from the start (19 Dec merge lesson). All
Code-node JS syntax-checked in node before import, and
the full deterministic chain (Validate → Check → Totals,
plus Report/Log/Parse-fallback) run offline in node for
all five fixtures and the schedule-demo path — exact,
zero correction to the preview fixtures. Fixtures also
recomputed independently in python (integer cents).

## Design decision (routing)

AI advisor brief runs ONLY when a Dec-31 shortfall
exists (`brief_route: AI_BRIEF`). Clean rosters,
trap-only, first-RMD-only and unknown-only rosters take
the deterministic branch: `advisor_brief: null` plus a
clear `next_step` line. Overall verdict is
ACTION_NEEDED with a shortfall, REVIEW_NEEDED for
first-RMD/unknown-only, else ALL_CLEAR. This keeps
T2/T3/T4 deterministic-live-testable and T1/T5 the AI
tests, mirroring yesterday.

## Status: morning 2026-12-30 — T2/T3/T4 PASS live, T5/T1 AI briefs PASS live clean on final build (after one prompt fix) — 5/5 paragraph still gated on prep re-run

First T5 attempt (07:56:09 PST) and its retry
(07:59:00 PST) both returned exact deterministic numbers
but a FLAWED brief: Farah (unknown, missing balance) was
mislabelled a first-RMD client with a 1 Apr 2027
deadline and double-RMD warning — the brief context's
"first-RMD remaining $0.00 (due 1 Apr 2027)" totals line
was being attached to the only separate-list client.
Fixed in the build (totals line now says "There is NO
first-RMD client on this roster…" when first-RMD total
is $0; prompt now forbids calling an unknown client a
first RMD), rebuilt, re-imported, re-published
(active=1 + webhook row re-verified), and re-tested:
T5 08:00:45 PST brief PASS clean, T1 08:02:08 PST brief
PASS clean (after 75s+ gap). T1's pre-fix run
(07:57:36 PST) was also clean. Following yesterday's
honesty pattern, the post text still carries NO 5/5
claim yet — only the three deterministic live tests,
plus a clearly-marked OPTIONAL 5/5 paragraph at the end
of `post-text-rmd.txt`. The 20:15 PST prep run re-runs
T5/T1 (spaced 75s+) and enables the 5/5 paragraph ONLY
if both pass clean again. Never claim a test that did
not pass in the run that gates publishing. Watch
specifically for the Farah/first-RMD conflation in the
prep briefs.

20:15 PST prep run MUST, before publishing:
1. Verify stack: plain curls only for localhost + public
   tunnel (never a monitoring command containing the
   literal pgrep patterns while a repair runs —
   AGENTS.md). Repair in foreground if down.
2. Re-run AI tests on the localhost webhook, spaced
   75s+: `bash run-rmd-tests.sh T5` (from staged or
   project dir), sleep 75, `bash run-rmd-tests.sh T1`;
   keep both copies' responses in sync. Transient empty
   Groq output = retry that test once.
   Expect T5 (Ayesha + Chen shortfalls, Dana Roth trap,
   Farah unknown): verdict ACTION_NEEDED, brief_route
   AI_BRIEF, shortfall 2, not_due 1, unknown 1, Dec-31
   shortfall $5,400, excise $1,350 at 25% / $540 at 10%,
   first-RMD $0, wrong-account excluded $2,400; brief
   lists ONLY Ayesha (required $20,000, taken $17,000,
   shortfall $3,000) and Chen (required $8,400, taken
   $6,000, shortfall $2,400, wrong-account $2,400 does
   not count), totals $5,400 / $1,350 / $540 exact,
   Farah named only as a fact to confirm with no amount
   and NEVER as a first RMD / 1 Apr 2027 / double-RMD
   (the morning flaw), Dana trap $0, no invented
   numbers, no distribution/tax-advice claim, ends with
   exactly "Draft for human review - no distribution
   has been placed and this is not tax advice; a CPA or
   advisor must review before any distribution."
   Expect T1 (full demo roster): verdict ACTION_NEEDED,
   brief_route AI_BRIEF, 6 clients, shortfall 2 (Ayesha
   $3,000, Chen $2,400 wrong-account excluded),
   first_rmd 1 (Bilal $10,000 separate due 2027-04-01,
   double-RMD warning), not_due 2 (Dana Roth $0, Eli
   $9,000 deferred), unknown 1 (Farah separate),
   Dec-31 shortfall $5,400, excise $1,350 / $540;
   brief grounded as above — Bilal separate only, never
   in the Dec-31 total, Farah confirm item only, traps
   never claimed as due.
3. ONLY if both pass clean, enable the OPTIONAL 5/5
   paragraph in `post-text-rmd.txt` exactly as its
   marker instructs (delete the "Live tests on the real
   webhook so far:" paragraph and the whole optional
   block, insert the 5/5 paragraph), in BOTH staged and
   project copies. If either brief is flawed (invented
   number, Farah called first-RMD or given an amount,
   Bilal/first-RMD added to the Dec-31 total, totals
   merged, trap claimed as due, distribution/tax-advice
   claim, missing human-review line), do NOT enable it
   — update the live-tests paragraph honestly to match
   actual results instead. Never claim a test that did
   not pass.
4. Public webhook re-verify with the no-AI T2 payload if
   the tunnel is back
   (`RMD_URL=https://chuck-jumbo-compress.ngrok-free.dev/webhook/rmd-deadline-checker bash run-rmd-tests.sh T2`);
   log honestly either way. Note: that overwrites the T2
   response file — copy it back / re-run localhost T2
   after, or record the public result here from the
   console output.
5. Screenshot: single wide white/light editor shot,
   tight-cropped 2922x1080, saved as
   `rmd-wide-1080.jpg` in BOTH
   `~/workspace/linkedin/staged/2026-12-30-rmd-deadline-checker/`
   and `~/workspace/projects/ai-rmd-deadline-checker/`,
   eye-checked (all 16 elements readable, tight readable
   crop, no UI chrome, no error badges). Editor: cloud
   browser only (browser="cloud"), never Fahad's device
   browser, no PDF page-save. Do not publish without it.
6. Report only if flaw/risk; otherwise leave the 21:00
   PST publish run to post + create the GitHub repo
   (ai-rmd-deadline-checker). Do not publish or create
   the repo in the prep run.

## Fixtures

Preview fixtures exact, zero correction, recomputed in
python and in the workflow's own Code-node JS
2026-12-30 before import (see build-rmd.py docstring):
check Wed 30 Dec 2026. Ayesha 75 own trad IRAs
492,000 / 24.6 = 20,000 required, 12,000 cash + 5,000
QCD = 17,000 taken, SHORTFALL 3,000, excise 750 / 300;
Chen inherited (owner died 2022 after RBD, empty by
31 Dec 2032) required 8,400, 6,000 from inherited IRA
counts, 2,400 from own IRA does NOT count, SHORTFALL
2,400, excise 600 / 240; TOTAL Dec-31 shortfall 5,400,
excise 1,350 (25%) / 540 (10% corrected); Bilal 73
first RMD 265,000 / 26.5 = 10,000 due 1 Apr 2027
separate with double-RMD warning; Dana Roth trap $0;
Eli still-working non-5% plan-allows trap $9,000
deferred $0 due; Farah balance missing UNKNOWN
separate.
T2 clean roster: Grace 246,000 / 24.6 = 10,000 met in
full, Hassan 401(k) required 7,500 taken 8,000 met,
Dana Roth trap — ALL_CLEAR, deterministic, shortfall
$0, brief null, no AI.
T3 traps + unknown only: Dana Roth $0, Eli $9,000
deferred, Farah unknown, Iris inherited owner died
2023 before RBD (no annual RMD, empty by 2033) —
REVIEW_NEEDED, deterministic, shortfall $0, brief null
+ next-step line, no AI.
T4 first-RMD / still-working / inherited rules: Bilal
first RMD $10,000 separate, Eli deferred, Jamal
still-working but >5% owner (exception denied) required
11,000 taken 11,000 MET, Iris before-RBD not due —
REVIEW_NEEDED, deterministic, shortfall $0, brief null,
no AI.
T5 partial roster: Ayesha + Chen shortfalls, Dana trap,
Farah unknown — ACTION_NEEDED, AI_BRIEF, Dec-31
shortfall $5,400, excise $1,350 / $540.

## Results (2026-12-30, PST, localhost webhook)

| Test | Time | HTTP | Result |
|---|---|---|---|
| T2 clean roster (no AI) | 07:56:07, 1s | 200 | PASS live: ALL_CLEAR, DETERMINISTIC, met 2 (Grace $10,000/$10,000, Hassan $7,500/$8,000), not_due 1 (Dana Roth $0), shortfall $0, brief null. No AI branch. |
| T3 traps + unknown only (no AI) | 07:56:08, <1s | 200 | PASS live: REVIEW_NEEDED, DETERMINISTIC, not_due 3 (Dana $0, Eli $9,000 deferred, Iris before-RBD no annual), unknown 1 (Farah separate), shortfall $0, brief null + next-step line. No AI branch. |
| T4 first-RMD / still-working / inherited (no AI) | 07:56:08, <1s | 200 | PASS live: REVIEW_NEEDED, DETERMINISTIC, first_rmd 1 (Bilal $10,000 separate due 2027-04-01), not_due 2 (Eli deferred, Iris), met 1 (Jamal >5% owner, exception denied, $11,000/$11,000), shortfall $0, brief null. No AI branch. |
| T5 partial roster (AI) attempt 1 | 07:56:09, 3s | 200 | Numbers PASS (ACTION_NEEDED, AI_BRIEF, shortfall $5,400, excise $1,350/$540, wrong-account $2,400 excluded) but brief FLAWED: Farah mislabelled first-RMD remaining $0 due 1 Apr 2027 + double-RMD warning. |
| T1 full demo roster (AI) pre-fix | 07:57:36, 3s | 200 | PASS live clean: ACTION_NEEDED, AI_BRIEF, 6 clients, shortfall 2 ($5,400), first_rmd 1 (Bilal $10,000 separate), not_due 2 (traps $0), unknown 1 (Farah separate), excise $1,350/$540; brief exact, ending exact. |
| T5 retry (AI) pre-fix | 07:59:00, 2s | 200 | Numbers PASS, brief FLAWED again the same way (Farah as first-RMD). Prompt/context fixed, rebuilt, re-imported, re-published. |
| T5 partial roster (AI) final build | 08:00:45, 2s | 200 | PASS live clean: ACTION_NEEDED, AI_BRIEF, shortfall $5,400 (Ayesha $3,000, Chen $2,400 wrong-account excluded), excise $1,350/$540, first-RMD $0, Dana trap $0, Farah confirm-only no amount, no invented numbers, no distribution/tax-advice claim, ends with exact human-review line. Prep re-run (75s+ spacing) still required before 5/5 claim. |
| T1 full demo roster (AI) final build | 08:02:08, 2s | 200 | PASS live clean: ACTION_NEEDED, AI_BRIEF, 6 clients, shortfall 2 ($5,400), first_rmd 1 (Bilal $10,000 separate, double-RMD warning), not_due 2 (traps $0), unknown 1 (Farah separate), excise $1,350/$540; brief grounded per client, totals never merged, ends with exact human-review line. Prep re-run still required before 5/5 claim. |

## Prep run 2026-12-30 20:15 PST — PASS, ready for 21:00 publish

- Stack at prep start: localhost HTTP 000, public tunnel HTTP 404
  (VM restart wiped stack). Foreground `repair.sh` restored it:
  localhost 200, public tunnel 200, STACK OK. Plain curls only.
- T5 re-run 20:15:07 PST localhost: HTTP 200, 3s, PASS clean —
  ACTION_NEEDED, AI_BRIEF, shortfall 2, not_due 1, unknown 1,
  Dec-31 shortfall $5,400 (Ayesha $20,000/$17,000/$3,000; Chen
  $8,400/$6,000/$2,400, wrong-account $2,400 does not count),
  excise $1,350 at 25% / $540 at 10%, Dana Roth trap $0, Farah
  confirm-only with NO amount and never called a first RMD /
  given a 1 Apr 2027 deadline / double-RMD warning (morning flaw
  did NOT recur), no invented numbers, brief ends with the exact
  human-review line.
- T1 re-run 20:16:32 PST localhost (75s+ after T5): HTTP 200, 3s,
  PASS clean — ACTION_NEEDED, AI_BRIEF, 6 clients, shortfall
  $5,400, excise $1,350/$540, Bilal first RMD $10,000 separate due
  1 Apr 2027 with double-RMD warning (never in Dec-31 total),
  Dana + Eli traps $0 due ($9,000 deferred), Farah unknown
  separate, brief ends with the exact human-review line.
- Both briefs passed clean, so the OPTIONAL 5/5 paragraph was
  enabled in `post-text-rmd.txt` exactly per its marker (live-tests
  paragraph + optional block deleted, 5/5 paragraph inserted) in
  BOTH staged and project copies (verified identical).
- Public webhook verify 20:16:49 PST: T2 via
  https://chuck-jumbo-compress.ngrok-free.dev/webhook/rmd-deadline-checker
  HTTP 200, ALL_CLEAR, DETERMINISTIC, shortfall $0, brief null —
  PASS. Localhost T2 re-run after to restore the response file;
  responses synced to project copy.
- Screenshot: `rmd-wide-1080.jpg` (2922x1080) saved in BOTH staged
  and project dirs, eye-checked — single wide white/light-mode
  editor shot, all 16 elements (15 nodes + README sticky) readable
  in one frame, tight crop, no UI chrome, no error badges. Cloud
  browser only.
- NOT published, NO GitHub repo created in prep — 21:00 PST publish
  run posts `post-text-rmd.txt` + `rmd-wide-1080.jpg` (CTA DM "RMD")
  and creates public repo `ai-rmd-deadline-checker`. Never repeat
  AI RMD Deadline Checker / CTA "RMD" after tonight.
