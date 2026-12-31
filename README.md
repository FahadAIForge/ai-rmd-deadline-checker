# AI RMD Deadline Checker

An n8n workflow that checks every client on a roster
before the December 31 RMD deadline — because a client
who "took something out" can still be short if the money
came from the wrong account.

## The problem

One day before December 31, two clients were **$5,400**
short of their required minimum distributions — and one
of them had already taken the money, just from the wrong
IRA.

Checks the checker applies, in deterministic Code
(integer cents, never AI arithmetic):

- **Required amount** — custodian amount when given, else
  prior 31-Dec balance / divisor (Uniform Lifetime Table:
  age 73 = 26.5, age 75 = 24.6). Ayesha, 75:
  $492,000 / 24.6 = **$20,000**.
- **Eligible taken, right account only** — own
  trad/SEP/SIMPLE IRAs may aggregate; each 401(k) plan
  separately; an inherited IRA can **never** be satisfied
  from an own IRA. Chen took $6,000 from his inherited
  IRA plus $2,400 from his own IRA: only the $6,000
  counts, shortfall **$2,400**.
- **QCD counts** — a qualified charitable distribution
  counts toward the RMD up to the 2026 $111,000 cap.
  Ayesha's $12,000 cash + $5,000 QCD = $17,000 taken,
  shortfall **$3,000**.
- **Excise exposure** — 25% of the Dec-31 shortfall,
  10% if corrected timely. Demo total: **$5,400**
  shortfall, **$1,350 / $540** exposure.
- **First RMD can wait** — Bilal turned 73 in 2026:
  $265,000 / 26.5 = **$10,000**, deadline 1 Apr 2027,
  kept separate with the double-RMD-in-2027 warning,
  never a Dec-31 shortfall.
- **Traps stay $0** — Dana's Roth IRA: no lifetime RMD
  for the owner. Eli still working, non-5% owner,
  current-employer 401(k) plan allows delay: **$9,000
  deferred**, not due. The still-working exception never
  applies to IRAs, former-employer plans or >5% owners.
- **Inherited rules** — owner died 2020+ on/after the
  required beginning date: annual RMDs plus empty by
  31 Dec of the 10th-anniversary year (Chen: 2032).
  Died before RBD: no annual RMD, year-10 empty only.

**Honest limits:** missing prior 31-Dec balance/divisor
or unknown inherited facts = **UNKNOWN**, never guessed,
and kept separate from every total (Farah on the demo).
Dec-31 shortfall, first-RMD remaining, deferred/not-due
and unknown totals are never merged. The AI never places
a distribution. No distribution has been placed and this
is not tax advice; a CPA or advisor must review before
any distribution.

## How it works

Trigger: roster webhook `POST /rmd-deadline-checker`
plus a daily Schedule Trigger (07:00) that runs the
labelled demo roster until a real roster feed is
connected.

Input: `roster_label`, `check_date`, `clients` — name,
age in 2026 (or birth year), account type
(`own_trad_ira` / `401k` / `roth_ira` /
`inherited_trad_ira`), prior 31-Dec balance, divisor,
custodian required amount, 2026 distributions (amount,
`cash`|`qcd`, from which account), first-RMD-year flag,
still-working / >5%-owner / plan-allows-delay flags,
inherited owner death year + died on/after RBD flag.

Deterministic Code decides in integer cents — AI never
touches the numbers:

- **SHORTFALL** — eligible taken below required, due
  31 Dec 2026, excise 25% / 10% corrected
- **MET** — required amount satisfied from the correct
  account
- **FIRST_RMD** — first-year RMD remaining, due
  1 Apr 2027, separate, double-RMD warning
- **NOT_DUE** — Roth owner / still-working delay /
  inherited-before-RBD trap, $0 due
- **UNKNOWN** — balance/divisor/inherited facts missing,
  never guessed, kept separate

Overall verdict **ACTION_NEEDED** when a Dec-31
shortfall exists, **REVIEW_NEEDED** for first-RMD/
unknown-only rosters, else **ALL_CLEAR**. The AI (Groq)
only drafts the advisor/client reminder brief when a
Dec-31 shortfall exists, only from the verified numbers;
clean/trap/first-RMD/unknown-only rosters get the
deterministic report with `advisor_brief: null`. No
Gmail/Sheets nodes.

## Demo roster (Wed 30 Dec 2026)

| Client | Account | Result |
|---|---|---|
| Ayesha, 75 | own trad IRAs | SHORTFALL $3,000 (required $20,000, taken $12,000 + $5,000 QCD) |
| Chen | inherited trad IRA | SHORTFALL $2,400 (required $8,400, $6,000 counts, own-IRA $2,400 excluded) |
| Bilal, 73 | own trad IRA, first RMD | FIRST_RMD $10,000 due 1 Apr 2027 (separate) |
| Dana, 76 | Roth IRA | NOT_DUE $0 (no lifetime RMD) |
| Eli, 74 | 401(k), still working | NOT_DUE $0 ($9,000 deferred) |
| Farah, 74 | own trad IRA | UNKNOWN (balance missing, separate) |

Dec-31 shortfall: **$5,400**. Excise exposure **$1,350**
at 25% / **$540** at 10% corrected. First-RMD **$10,000**
separate.

## Run it

Import `rmd.json` into n8n (workflow `Rmd30`), publish
it, then:

```bash
bash run-rmd-tests.sh        # T2 T3 T4 T5, 75s gap, T1
RMD_URL=https://your-n8n/webhook/rmd-deadline-checker bash run-rmd-tests.sh T1
```

See `TESTS.md` for fixtures and live results.
