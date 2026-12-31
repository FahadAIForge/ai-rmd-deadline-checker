#!/usr/bin/env python3
"""Build the AI RMD Deadline Checker n8n workflow JSON.

One day before December 31, two clients were $5,400 short
of their required minimum distributions - and one of them
had already taken the money, just from the wrong IRA.
Trigger: rmd-deadline-checker webhook POST (one client
roster: check date, clients with age in 2026 / birth year,
account type own trad IRA / 401k / Roth IRA / inherited
IRA, prior 31-Dec-2025 balance, divisor or custodian
required amount, 2026 distributions cash vs QCD and from
which account, first-RMD-year flag, still-working + >5%
owner + plan-allows-delay flags, inherited owner death
year + died on/after required beginning date) + a daily
Schedule Trigger that runs the labelled demo roster until
a real roster feed is connected. Deterministic Code
(integer cents) applies: RMD age 73 born 1951-1959, 75
born 1960+; required = prior 31-Dec balance / Uniform
Lifetime Table divisor (73 = 26.5, 75 = 24.6) or the
custodian amount when given; own trad/SEP/SIMPLE IRAs may
aggregate, 401(k) each plan separately, an inherited IRA
can never be satisfied from an own IRA (wrong-account
distributions flagged, never counted); QCD counts toward
the RMD up to the 2026 $111,000 cap; first RMD may wait
until 1 Apr following year (kept separate, double-RMD
warning, never a Dec-31 shortfall); Roth IRA owner has no
lifetime RMD (trap $0); still-working exception only for
the current-employer plan when the plan allows and the
client is not a >5% owner (trap $0, deferred amount
shown); inherited owner died 2020+ on/after RBD = annual
RMDs + empty by 31 Dec of the 10th-anniversary year,
before RBD = no annual RMD, year-10 empty only; missing
balance/divisor or unknown inherited facts = UNKNOWN,
never guessed, kept separate. Dec-31 shortfall excise
exposure 25%, 10% if corrected timely. AI (Groq) drafts
ONLY the advisor/client reminder brief, only when a
Dec-31 shortfall exists, only from verified numbers; it
never places a distribution and never gives tax advice.
CPA/advisor review required. Clean/trap/unknown-only
rosters get the deterministic report with
advisor_brief=null.

Verified rules (searched 29 Dec 2026, see PREVIEW.md):
SECURE 2.0 RMD ages; first-RMD 1 Apr rule with two
taxable RMDs that year; ULT divisors 73 = 26.5,
75 = 24.6; missed-RMD excise 25% / 10% corrected
(Form 5329); aggregation rules per account type; Roth
IRA no lifetime RMD; still-working exception limits;
inherited 10-year rule annual-RMD split on RBD; QCD
age 70.5+, 2026 cap $111,000, direct IRA-to-charity,
counts toward RMD, complete by 31 Dec.

Demo fixtures (python-verified, exact): check Wed
30 Dec 2026. (1) Ayesha, 75, own trad IRAs aggregated:
492,000 / 24.6 = 20,000 required; taken 12,000 cash +
5,000 QCD = 17,000; SHORTFALL 3,000 due 31 Dec; excise
750 (25%) / 300 (10% corrected). (2) Chen, inherited
trad IRA, owner died 2022 after RBD (annual RMD, empty
by 31 Dec 2032): required 8,400 custodian amount, taken
6,000 from inherited IRA; extra 2,400 from his OWN IRA
does NOT count; SHORTFALL 2,400; excise 600 / 240.
TOTAL Dec-31 shortfall 5,400; excise 1,350 / 540.
(3) Bilal, turned 73 in 2026, FIRST RMD: 265,000 / 26.5
= 10,000, taken 0 - NOT a Dec-31 shortfall, deadline
1 Apr 2027, separate with double-RMD-in-2027 warning.
Traps $0: (4) Dana Roth IRA owner, no lifetime RMD;
(5) Eli still working, non-5% owner, current-employer
401(k) plan allows delay, required 9,000 deferred not
due. (6) Farah prior 31-Dec balance missing - UNKNOWN,
separate, never guessed.
"""
import json
import uuid

WORKFLOW_ID = "Rmd30"
WORKFLOW_NAME = "AI RMD Deadline Checker"
WEBHOOK_PATH = "rmd-deadline-checker"
GROQ_CREDENTIAL_ID = "7JX1ltl0qs1xrSEY"
WEBHOOK_ID = "1f4a8d14-2729-4b67-abbd-7018a3ec762b"
ENDING = ("Draft for human review - no distribution has been placed and "
          "this is not tax advice; a CPA or advisor must "
          "review before any distribution.")


def nid():
    return str(uuid.uuid4())


VALIDATE_JS = """const body = $json.body || $json;
// Schedule Trigger runs carry no roster: fall back to
// the labelled demo roster so the daily run is runnable
// as-is. In live use the webhook forwards one client
// roster. Missing balance / divisor / inherited facts
// are kept missing on purpose - the checker marks them
// UNKNOWN, never guesses.
const DEMO = {
  roster_label: 'Demo client roster - Wed 30 Dec 2026',
  check_date: '2026-12-30',
  clients: [
    {client_id: 'C1', name: 'Ayesha', age_in_2026: 75, account_type: 'own_trad_ira', prior_dec31_balance: 492000, divisor: 24.6, custodian_required_amount: null, distributions: [{amount: 12000, kind: 'cash', from_account: 'own_ira'}, {amount: 5000, kind: 'qcd', from_account: 'own_ira'}], first_rmd_year: false},
    {client_id: 'C2', name: 'Chen', age_in_2026: 58, account_type: 'inherited_trad_ira', prior_dec31_balance: null, divisor: null, custodian_required_amount: 8400, distributions: [{amount: 6000, kind: 'cash', from_account: 'inherited_ira'}, {amount: 2400, kind: 'cash', from_account: 'own_ira'}], first_rmd_year: false, inherited_owner_death_year: 2022, owner_died_on_or_after_rbd: true},
    {client_id: 'C3', name: 'Bilal', age_in_2026: 73, account_type: 'own_trad_ira', prior_dec31_balance: 265000, divisor: 26.5, custodian_required_amount: null, distributions: [], first_rmd_year: true},
    {client_id: 'C4', name: 'Dana', age_in_2026: 76, account_type: 'roth_ira', prior_dec31_balance: 300000, divisor: null, custodian_required_amount: null, distributions: [], first_rmd_year: false},
    {client_id: 'C5', name: 'Eli', age_in_2026: 74, account_type: '401k', prior_dec31_balance: null, divisor: null, custodian_required_amount: 9000, distributions: [], first_rmd_year: false, still_working: true, over_5pct_owner: false, plan_allows_delay: true},
    {client_id: 'C6', name: 'Farah', age_in_2026: 74, account_type: 'own_trad_ira', prior_dec31_balance: null, divisor: 25.5, custodian_required_amount: null, distributions: [{amount: 4000, kind: 'cash', from_account: 'own_ira'}], first_rmd_year: false}
  ]
};
const hasClients = Array.isArray(body.clients);
const src = hasClients ? body : DEMO;
if (!src.clients.length) throw new Error('Invalid roster: clients must be a non-empty array');
function norm(v) {
  if (v === null || v === undefined) return null;
  const s = v.toString().trim().toLowerCase().replace(/[\\s-]+/g, '_');
  return s === '' ? null : s;
}
function cents(v) {
  return (typeof v === 'number' && isFinite(v)) ? Math.round(v * 100) : null;
}
function num(v) {
  return (typeof v === 'number' && isFinite(v)) ? v : null;
}
function boolOrNull(v) { return v === true ? true : (v === false ? false : null); }
const meta = {
  roster_label: (src.roster_label || 'Client roster').toString().trim(),
  check_date: (typeof src.check_date === 'string' && /^\\d{4}-\\d{2}-\\d{2}$/.test(src.check_date.trim())) ? src.check_date.trim() : '2026-12-30',
  source: hasClients ? 'webhook' : 'schedule-demo'
};
return src.clients.map(function(x, i) {
  if (!x || !x.name) throw new Error('Invalid roster: client #' + (i + 1) + ' needs a name');
  const dists = Array.isArray(x.distributions) ? x.distributions.map(function(d) {
    return {
      amount_cents: cents(d && d.amount),
      kind: norm(d && d.kind) || 'cash',
      from_account: norm(d && d.from_account)
    };
  }) : [];
  return {json: Object.assign({}, meta, {
    seq: i,
    client_id: x.client_id ? x.client_id.toString().trim() : 'C' + (i + 1),
    name: x.name.toString().trim(),
    age_in_2026: num(x.age_in_2026),
    birth_year: num(x.birth_year),
    account_type: norm(x.account_type),
    prior_dec31_balance_cents: cents(x.prior_dec31_balance),
    divisor: num(x.divisor),
    custodian_required_cents: cents(x.custodian_required_amount),
    distributions: dists,
    first_rmd_year: x.first_rmd_year === true,
    still_working: boolOrNull(x.still_working),
    over_5pct_owner: boolOrNull(x.over_5pct_owner),
    plan_allows_delay: boolOrNull(x.plan_allows_delay),
    inherited_owner_death_year: num(x.inherited_owner_death_year),
    owner_died_on_or_after_rbd: boolOrNull(x.owner_died_on_or_after_rbd)
  })};
});
"""

CHECK_JS = """// Deterministic per-client RMD check - AI never touches
// this. Integer cents. Required = custodian amount when
// given, else prior 31-Dec balance / divisor (given, or
// Uniform Lifetime Table by age). Eligible distributions
// must come from the right account group: own trad/SEP/
// SIMPLE IRAs aggregate; 401(k) plan separately; an
// inherited IRA can never be satisfied from an own IRA.
// QCD counts toward the RMD up to the 2026 $111,000 cap.
// Roth IRA owner: no lifetime RMD. Still-working delay:
// current-employer plan only, plan must allow, never a
// >5% owner, never an IRA. First RMD: deadline 1 Apr
// following year, separate, double-RMD warning. Inherited
// died 2020+ on/after RBD: annual RMD + empty by 31 Dec
// of 10th-anniversary year; before RBD: no annual RMD.
// Missing balance/divisor/inherited facts = UNKNOWN,
// never guessed.
function money(c) { return c === null || c === undefined ? 'UNKNOWN' : '$' + (c / 100).toFixed(2); }
const ULT = {72: 27.4, 73: 26.5, 74: 25.5, 75: 24.6, 76: 23.7, 77: 22.9, 78: 22.0, 79: 21.1, 80: 20.2, 81: 19.4, 82: 18.5, 83: 17.7, 84: 16.8, 85: 16.0, 86: 15.2, 87: 14.4, 88: 13.7, 89: 12.9, 90: 12.2};
const OWN_IRA = {own_trad_ira: 1, trad_ira: 1, sep_ira: 1, simple_ira: 1, own_ira: 1};
const INHERITED = {inherited_trad_ira: 1, inherited_ira: 1};
const PLAN = {'401k': 1, '401_k': 1, '457b': 1, '403b': 1};
const QCD_CAP_C = 11100000;
return $input.all().map(function(item) {
  const e = item.json;
  const flags = [];
  const unknown_reasons = [];
  const age = e.age_in_2026 !== null ? e.age_in_2026
    : (e.birth_year !== null ? 2026 - e.birth_year : null);
  const isRoth = e.account_type === 'roth_ira';
  const isInherited = !!INHERITED[e.account_type];
  const isPlan = !!PLAN[e.account_type];
  const isOwnIra = !!OWN_IRA[e.account_type];
  if (!isRoth && !isInherited && !isPlan && !isOwnIra) {
    unknown_reasons.push('account type "' + (e.account_type || 'missing') + '" is unknown, so aggregation and deadline rules cannot be decided');
  }
  // Required amount (before trap/deadline routing).
  let required_c = null, divisor_used = null;
  if (e.custodian_required_cents !== null) { required_c = e.custodian_required_cents; }
  else if (e.prior_dec31_balance_cents !== null) {
    divisor_used = e.divisor !== null ? e.divisor : (age !== null ? (ULT[age] || null) : null);
    if (divisor_used) required_c = Math.round(e.prior_dec31_balance_cents / divisor_used);
    else if (!isRoth) unknown_reasons.push('no divisor given and age ' + (age === null ? 'is missing' : age) + ' has no Uniform Lifetime Table divisor on file, so the required amount cannot be computed');
  } else if (!isRoth) {
    unknown_reasons.push('prior 31-Dec balance is missing and no custodian required amount was given, so the required amount cannot be computed');
  }
  // Eligible vs wrong-account distributions.
  let eligible_c = 0, qcd_counted_c = 0, wrong_c = 0;
  const wrong_details = [];
  (e.distributions || []).forEach(function(d) {
    if (d.amount_cents === null) {
      unknown_reasons.push('a 2026 distribution is missing its amount, so eligible taken cannot be verified');
      return;
    }
    const fromOwn = !!OWN_IRA[d.from_account] || d.from_account === 'ira';
    const fromInherited = !!INHERITED[d.from_account];
    const fromPlan = !!PLAN[d.from_account];
    let counts = false;
    if (isOwnIra && fromOwn) counts = true;
    if (isInherited && fromInherited) counts = true;
    if (isPlan && fromPlan) counts = true;
    if (!counts) {
      wrong_c += d.amount_cents;
      wrong_details.push(money(d.amount_cents) + ' from ' + (d.from_account || 'unknown account'));
      return;
    }
    if (d.kind === 'qcd') {
      const room = Math.max(0, QCD_CAP_C - qcd_counted_c);
      const counted = Math.min(d.amount_cents, room);
      qcd_counted_c += counted;
      eligible_c += counted;
      if (counted < d.amount_cents) flags.push(e.name + ': QCD ' + money(d.amount_cents)
        + ' exceeds the 2026 $111,000.00 QCD cap - only ' + money(counted) + ' counts toward the RMD');
    } else {
      eligible_c += d.amount_cents;
    }
  });
  let status = null, shortfall_c = 0, first_remaining_c = 0, deferred_c = 0;
  let deadline = '2026-12-31', empty_by = null;
  if (isInherited) {
    if (e.inherited_owner_death_year === null || e.owner_died_on_or_after_rbd === null) {
      unknown_reasons.push('inherited owner death year or died-on/after-required-beginning-date fact is missing, so whether an annual RMD is due cannot be decided');
    } else {
      empty_by = (e.inherited_owner_death_year + 10) + '-12-31';
    }
  }
  if (unknown_reasons.length) {
    status = 'UNKNOWN';
    flags.push(e.name + ' UNKNOWN - ' + unknown_reasons.join('; ')
      + '; kept separate from every shortfall total, never guessed');
  } else if (isRoth) {
    status = 'NOT_DUE';
    required_c = 0;
    flags.push(e.name + ' NOT_DUE - Roth IRA owner has no lifetime RMD, $0 due (trap: a balance on the roster does not create a deadline)');
  } else if (isInherited && e.owner_died_on_or_after_rbd === false && e.inherited_owner_death_year >= 2020) {
    status = 'NOT_DUE';
    deferred_c = 0;
    flags.push(e.name + ' NOT_DUE - inherited owner died ' + e.inherited_owner_death_year
      + ' before the required beginning date, so no annual RMD is due; the account must still be emptied by ' + empty_by);
  } else if (isPlan && e.still_working === true && e.over_5pct_owner === false && e.plan_allows_delay === true) {
    status = 'NOT_DUE';
    deferred_c = required_c;
    flags.push(e.name + ' NOT_DUE - still working, not a >5% owner, current-employer plan allows delay: required '
      + money(required_c) + ' is deferred, $0 due 31 Dec (trap: the still-working exception never applies to IRAs or former-employer plans)');
  } else if (e.first_rmd_year) {
    first_remaining_c = Math.max(0, required_c - eligible_c);
    deadline = '2027-04-01';
    if (first_remaining_c > 0) {
      status = 'FIRST_RMD';
      flags.push(e.name + ' FIRST_RMD - turned ' + age + ' in 2026, first required amount ' + money(required_c)
        + (divisor_used ? ' (' + money(e.prior_dec31_balance_cents) + ' / ' + divisor_used + ')' : '')
        + ', taken ' + money(eligible_c) + ', remaining ' + money(first_remaining_c)
        + ' may wait until 1 Apr 2027 - NOT a Dec-31 shortfall, kept separate; warning: delaying puts two taxable RMDs in 2027');
    } else {
      status = 'MET';
      flags.push(e.name + ' MET - first RMD ' + money(required_c) + ' already taken ' + money(eligible_c) + ', $0 remaining');
    }
  } else {
    shortfall_c = Math.max(0, required_c - eligible_c);
    if (shortfall_c > 0) {
      status = 'SHORTFALL';
      flags.push(e.name + ' SHORTFALL - required ' + money(required_c)
        + (divisor_used ? ' (' + money(e.prior_dec31_balance_cents) + ' / ' + divisor_used + ', age ' + age + ')' : ' (custodian amount)')
        + ', eligible taken ' + money(eligible_c)
        + (qcd_counted_c > 0 ? ' including ' + money(qcd_counted_c) + ' QCD' : '')
        + ', shortfall ' + money(shortfall_c) + ' due 31 Dec 2026; excise exposure '
        + money(Math.round(shortfall_c * 0.25)) + ' at 25% / ' + money(Math.round(shortfall_c * 0.10)) + ' at 10% if corrected timely');
    } else {
      status = 'MET';
      flags.push(e.name + ' MET - required ' + money(required_c) + ', eligible taken ' + money(eligible_c) + ', $0 shortfall');
    }
    if (isInherited) flags.push(e.name + ': inherited owner died ' + e.inherited_owner_death_year
      + ' on/after the required beginning date - annual RMDs required, account must be emptied by ' + empty_by);
    if (isPlan && e.still_working === true && e.over_5pct_owner === true) flags.push(e.name
      + ': still working but a >5% owner, so the still-working exception does NOT apply - the 31 Dec deadline stands');
    if (isPlan && e.still_working === true && e.plan_allows_delay === false) flags.push(e.name
      + ': still working but the plan does not allow delay, so the 31 Dec deadline stands');
  }
  if (wrong_c > 0 && status !== 'UNKNOWN') flags.push(e.name + ': ' + wrong_details.join('; ')
    + ' does NOT count toward this ' + (isInherited ? 'inherited IRA' : (isPlan ? 'plan' : 'IRA'))
    + ' RMD - wrong-account distributions never satisfy it, ' + money(wrong_c) + ' excluded from eligible taken');
  const action_item = status === 'SHORTFALL'
    ? e.name + ': take ' + money(shortfall_c) + ' more from the correct account by 31 Dec 2026 (required '
      + money(required_c) + ', eligible taken ' + money(eligible_c)
      + (wrong_c > 0 ? ', ' + money(wrong_c) + ' taken from the wrong account does not count' : '')
      + '); excise exposure ' + money(Math.round(shortfall_c * 0.25)) + ' at 25% / '
      + money(Math.round(shortfall_c * 0.10)) + ' at 10% if corrected timely'
    : (status === 'FIRST_RMD'
      ? e.name + ': first RMD remaining ' + money(first_remaining_c) + ' may wait until 1 Apr 2027 (separate from the Dec-31 shortfall); delaying puts two taxable RMDs in 2027 - decide deliberately'
      : (status === 'UNKNOWN'
        ? e.name + ': confirm ' + unknown_reasons.join('; ') + ' - kept separate, never guessed'
        : null));
  const line = e.name + ': ' + status
    + (required_c !== null ? ', required ' + money(required_c) : ', required UNKNOWN')
    + ', eligible taken ' + money(eligible_c)
    + (shortfall_c > 0 ? ', SHORTFALL ' + money(shortfall_c) + ' due 2026-12-31' : '')
    + (status === 'FIRST_RMD' ? ', remaining ' + money(first_remaining_c) + ' due 2027-04-01 (separate)' : '')
    + (deferred_c > 0 ? ', deferred ' + money(deferred_c) + ', $0 due' : '')
    + (status === 'NOT_DUE' && deferred_c === 0 ? ', $0 due' : '')
    + (wrong_c > 0 ? ', wrong-account ' + money(wrong_c) + ' excluded' : '')
    + (status === 'UNKNOWN' ? ' (separate, never guessed)' : '');
  return {json: Object.assign({}, e, {
    status, age, flags, action_item, client_line: line,
    unknown_reasons, deadline, empty_by, divisor_used,
    required_cents: required_c, eligible_cents: eligible_c,
    qcd_counted_cents: qcd_counted_c, wrong_account_cents: wrong_c,
    shortfall_cents: shortfall_c, first_remaining_cents: first_remaining_c,
    deferred_cents: deferred_c,
    excise_25_cents: Math.round(shortfall_c * 0.25),
    excise_10_cents: Math.round(shortfall_c * 0.10),
    required_amount: required_c === null ? null : required_c / 100,
    eligible_amount: eligible_c / 100,
    shortfall_amount: shortfall_c / 100,
    first_remaining_amount: first_remaining_c / 100,
    deferred_amount: deferred_c / 100
  })};
});
"""

TOTALS_JS = """const meta = $('Validate Roster').first().json;
// Merge Clients appends SHORTFALL / MET / FIRST_RMD /
// NOT_DUE / UNKNOWN (+fallback). Dedupe by client_id,
// restore roster order, then deterministic totals in
// integer cents. Dec-31 shortfall, first-RMD remaining,
// deferred/not-due and unknown are kept separate - never
// merged, never guessed. AI advisor brief runs ONLY when
// a Dec-31 shortfall exists; clean/trap/first-RMD/
// unknown-only rosters return the deterministic report
// with advisor_brief=null. No distribution is placed and
// this is not tax advice.
const seen = {};
const clients = [];
$input.all().forEach(function(i) {
  const t = i.json;
  if (t && t.client_id && !seen[t.client_id]) { seen[t.client_id] = true; clients.push(t); }
});
if (!clients.length) throw new Error('RMD check failed: no clients reached the report');
clients.sort(function(a, b) { return a.seq - b.seq; });
function money(c) { return '$' + (c / 100).toFixed(2); }
function sum(key) { return clients.reduce(function(s, t) { return s + (t[key] || 0); }, 0); }
function count(status) { return clients.filter(function(t) { return t.status === status; }).length; }
const shortfall_c = sum('shortfall_cents');
const excise25_c = sum('excise_25_cents');
const excise10_c = sum('excise_10_cents');
const first_c = sum('first_remaining_cents');
const deferred_c = sum('deferred_cents');
const wrong_c = sum('wrong_account_cents');
const verdict = shortfall_c > 0 ? 'ACTION_NEEDED'
  : ((count('UNKNOWN') > 0 || first_c > 0) ? 'REVIEW_NEEDED' : 'ALL_CLEAR');
const brief_route = shortfall_c > 0 ? 'AI_BRIEF' : 'DETERMINISTIC';
const flags = [];
clients.forEach(function(t) { t.flags.forEach(function(f) { flags.push(f); }); });
const totals = {
  clients_total: clients.length,
  shortfall_count: count('SHORTFALL'),
  met_count: count('MET'),
  first_rmd_count: count('FIRST_RMD'),
  not_due_count: count('NOT_DUE'),
  unknown_count: count('UNKNOWN'),
  dec31_shortfall_total: shortfall_c / 100,
  excise_25_total: excise25_c / 100,
  excise_10_total: excise10_c / 100,
  first_rmd_remaining_total: first_c / 100,
  deferred_total: deferred_c / 100,
  wrong_account_excluded_total: wrong_c / 100,
  check_date: meta.check_date,
  dec31_deadline: '2026-12-31'
};
const action_lines = clients.filter(function(t) { return t.action_item && t.status === 'SHORTFALL'; })
  .map(function(t) { return t.action_item; });
const separate_lines = clients.filter(function(t) { return t.action_item && t.status !== 'SHORTFALL'; })
  .map(function(t) { return t.action_item; });
const totals_line = 'Dec-31 shortfall total ' + money(shortfall_c) + ' across ' + totals.shortfall_count
  + ' client(s), excise exposure ' + money(excise25_c) + ' at 25% / ' + money(excise10_c)
  + ' at 10% if corrected timely. ' + (first_c > 0
    ? 'First-RMD remaining ' + money(first_c) + ' (due 1 Apr 2027) is kept separate and is NOT in the Dec-31 total. '
    : 'There is NO first-RMD client on this roster - do not mention a first RMD, a 1 Apr 2027 deadline or a double-RMD warning for anyone. ')
  + 'Deferred/not-due '
  + money(deferred_c) + ' across ' + totals.not_due_count + ' trap client(s) at $0 due. Unknown '
  + totals.unknown_count + ' client(s) kept separate, never guessed. Wrong-account distributions excluded: '
  + money(wrong_c) + '.';
const brief_context = 'Roster: ' + meta.roster_label + '. Check date ' + meta.check_date
  + ', Dec-31 deadline 2026-12-31. ' + clients.length + ' clients checked. ' + totals_line
  + ' Shortfall action list (the ONLY clients with a Dec-31 amount due): '
  + (action_lines.length ? action_lines.join('; ') : 'none') + '.'
  + ' Separate list (first-RMD / unknown - do NOT add these to the Dec-31 shortfall total and do NOT give the unknown client any amount): '
  + (separate_lines.length ? separate_lines.join('; ') : 'none') + '.'
  + ' Met: ' + totals.met_count + ' client(s), $0 shortfall. Not-due traps: ' + totals.not_due_count
  + ' client(s) at $0 due - never claim a deadline for them.';
const next_step = verdict === 'ALL_CLEAR'
  ? 'All clear as entered: no Dec-31 shortfall, ' + totals.met_count + ' met, ' + totals.not_due_count
    + ' not due at $0. ' + totals_line
    + ' No distribution has been placed and this is not tax advice; a CPA or advisor must review before any distribution.'
  : (brief_route === 'AI_BRIEF'
    ? 'Advisor brief draft below. No distribution has been placed and this is not tax advice; a CPA or advisor must review before any distribution.'
    : 'Next step: no Dec-31 shortfall needs an advisor brief on this roster, but review is still needed - '
      + (separate_lines.join('; ') || totals_line)
      + '. No distribution has been placed and this is not tax advice; a CPA or advisor must review before any distribution.');
return [{json: {
  roster_label: meta.roster_label, check_date: meta.check_date,
  source: meta.source, clients: clients,
  client_lines: clients.map(function(t) { return t.client_line; }),
  action_lines: action_lines, separate_lines: separate_lines,
  totals: totals, verdict: verdict, brief_route: brief_route,
  flags: flags, totals_line: totals_line,
  brief_context: brief_context, advisor_brief: null, next_step: next_step,
  note: 'Checked ' + meta.check_date + ': Dec-31 shortfall ' + money(shortfall_c)
    + ', excise ' + money(excise25_c) + ' at 25% / ' + money(excise10_c) + ' at 10% corrected, first-RMD '
    + money(first_c) + ' separate due 1 Apr 2027, ' + totals.not_due_count + ' not-due trap(s) $0, '
    + totals.unknown_count + ' unknown separate. '
    + 'No distribution has been placed and this is not tax advice; a CPA or advisor must review before any distribution.'
}}];
"""

PARSE_JS = """// AI Agent output {output: '<json>'} for the flagged
// roster - recover the advisor brief draft and re-attach
// it to the checked roster. Every number always comes
// from RMD Totals Check, never the AI. The brief is a
// draft for a human to review - no distribution is
// placed, this is not tax advice, and a CPA or advisor
// must review before any distribution.
const base = $('RMD Totals Check').first().json;
function textOf(raw) {
  if (typeof raw === 'string') return raw.trim();
  if (raw && typeof raw === 'object') return (raw.output || raw.text || raw.message || '').toString().trim();
  return '';
}
let raw = textOf($json.output);
raw = raw.replace(/```json/gi, '').replace(/```/g, '').trim();
let parsed = null;
try { parsed = JSON.parse(raw); } catch (e) {
  const m = raw.match(/\\{[\\s\\S]*\\}/);
  if (m) { try { parsed = JSON.parse(m[0]); } catch (e2) { parsed = null; } }
}
let draft = parsed && parsed.advisor_brief ? parsed.advisor_brief.toString().trim() : '';
const fallback = 'Advisor brief draft for this roster: ' + base.action_lines.join('; ')
  + '. Dec-31 shortfall total $' + base.totals.dec31_shortfall_total.toFixed(2)
  + ', excise exposure $' + base.totals.excise_25_total.toFixed(2)
  + ' at 25% / $' + base.totals.excise_10_total.toFixed(2) + ' at 10% if corrected timely. '
  + base.totals_line + ' '
  + (base.separate_lines.length ? 'Kept separate: ' + base.separate_lines.join('; ') + '. ' : '')
  + 'Draft for human review - no distribution has been placed and this is not tax advice; a CPA or advisor must review before any distribution.';
return {json: Object.assign({}, base, {advisor_brief: draft || fallback})};
"""

BUILD_REPORT_JS = """const d = $json;
function esc(v) {
  return (v === null || v === undefined ? '-' : v.toString())
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}
function money(v) { return v === null || v === undefined ? 'UNKNOWN' : '$' + v.toFixed(2); }
const rows = d.clients.map(function(t) {
  return '<tr><td>' + esc(t.name) + '</td><td>' + esc(t.account_type) + '</td><td>'
    + esc(t.status) + '</td><td>' + money(t.required_amount) + '</td><td>'
    + money(t.eligible_amount) + '</td><td>'
    + (t.shortfall_amount > 0 ? money(t.shortfall_amount) + ' due 2026-12-31' : '-')
    + '</td><td>'
    + (t.first_remaining_amount > 0 ? money(t.first_remaining_amount) + ' due 2027-04-01 (separate)' : '-')
    + '</td><td>' + esc(t.flags.join('; ') || '-') + '</td></tr>';
}).join('');
const t = d.totals;
const html = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>RMD Deadline Check - ' + esc(d.roster_label) + '</title></head><body>'
  + '<h1>RMD Deadline Check</h1>'
  + '<p>' + esc(d.roster_label) + ' | Check date: ' + esc(d.check_date)
  + ' | Dec-31 deadline: 2026-12-31 | Verdict: ' + d.verdict + '</p>'
  + '<p><strong>Dec-31 shortfall ' + money(t.dec31_shortfall_total) + ', excise exposure '
  + money(t.excise_25_total) + ' at 25% / ' + money(t.excise_10_total) + ' at 10% corrected. '
  + 'First-RMD remaining ' + money(t.first_rmd_remaining_total) + ' separate (1 Apr 2027). '
  + t.not_due_count + ' not-due trap(s) $0, ' + t.unknown_count + ' unknown separate.</strong></p>'
  + '<p>' + esc(d.totals_line) + '</p>'
  + '<table border="1" cellpadding="6"><tr><th>Client</th><th>Account</th><th>Status</th><th>Required</th><th>Eligible taken</th><th>Dec-31 shortfall</th><th>First-RMD remaining</th><th>Flags</th></tr>' + rows + '</table>'
  + (d.advisor_brief ? '<p><em>' + esc(d.advisor_brief) + '</em></p>' : '<p><em>' + esc(d.next_step) + '</em></p>')
  + '<p><small>Deterministic code decides in integer cents: required = custodian amount or prior 31-Dec balance / divisor (Uniform Lifetime Table, 73 = 26.5, 75 = 24.6); own trad/SEP/SIMPLE IRAs aggregate, 401(k) each plan separately, inherited IRA never satisfied from an own IRA; QCD counts up to the 2026 $111,000 cap; first RMD may wait until 1 Apr following year (separate, double-RMD warning); Roth IRA owner no lifetime RMD; still-working delay only current-employer plan, plan must allow, never a >5% owner; inherited died on/after RBD = annual RMDs + empty by 31 Dec of 10th-anniversary year, before RBD = year-10 empty only; missing balance/divisor/inherited facts = UNKNOWN, never guessed, kept separate. Excise 25% of shortfall, 10% if corrected timely. AI only drafts the advisor brief from the verified numbers when a Dec-31 shortfall exists. No distribution is placed and this is not tax advice; a CPA or advisor must review before any distribution.</small></p>'
  + '</body></html>';
return [{json: Object.assign({}, d, {report_html: html})}];
"""

LOG_JS = """const d = $json;
return [{json: {
  logged: true,
  roster_label: d.roster_label,
  check_date: d.check_date,
  source: d.source,
  verdict: d.verdict,
  totals: d.totals,
  flags: d.flags,
  summary: 'RMD deadline check ' + d.roster_label + ': ' + d.verdict + ', $'
    + d.totals.dec31_shortfall_total + ' Dec-31 shortfall, $'
    + d.totals.excise_25_total + ' excise at 25% / $'
    + d.totals.excise_10_total + ' at 10% corrected, $'
    + d.totals.first_rmd_remaining_total + ' first-RMD separate, '
    + d.totals.not_due_count + ' not-due traps $0, '
    + d.totals.unknown_count + ' unknown separate.'
}}];
"""

DRAFT_PROMPT = (
    "={{ '<context>You draft a short advisor/client reminder brief for one client roster checked by deterministic code - you did NOT decide any number, and you must never say any distribution has been placed, and never give tax advice. A CPA or advisor must review before any distribution. Use ONLY the verified numbers and lists given; never invent a number, name or fact that is not in the input. The shortfall action list is the ONLY clients with a Dec-31 amount due, each with its exact required, eligible taken and shortfall amounts. First-RMD and unknown clients go on a separate list only, never added to the Dec-31 shortfall total, and the unknown client gets no amount. Not-due trap clients have $0 due - never claim a deadline for them. Wrong-account distributions never count toward an inherited IRA or plan RMD.</context>'"
    " + '<task>Return ONLY one JSON object, no markdown, no fences, no commentary, with flat keys: verdict, advisor_brief.</task>'"
    " + '<input>Verdict: ' + $json.verdict + ' | ' + $json.brief_context + '</input>'"
    " + '<rules>verdict must be exactly the verdict given. advisor_brief: under 200 words, plain and direct, addressed to the advisor/CPA reviewing the roster before December 31. Name each shortfall client with exact required, eligible taken and shortfall amounts and the 31 Dec 2026 deadline, including any wrong-account amount that does not count. Then the Dec-31 shortfall total and the 25% and 10% excise exposure exactly as given. Then name each separate-list client only as separate, exactly as the separate list describes them: a client described as first RMD is due 1 Apr 2027 with the double-RMD warning; a client described as confirm/unknown is ONLY a fact to confirm with no amount - never call an unknown client a first RMD, never give them a 1 Apr 2027 deadline or a double-RMD warning. Never add a number or fact not in the input. End with exactly: " + ENDING + "</rules>' }}"
)

STICKY = """## AI RMD Deadline Checker (demo roster - schedule runs labelled demo)
One day before December 31, two clients were $5,400 short of their required minimum distributions - and one of them had already taken the money, just from the wrong IRA. Roster Webhook POST /rmd-deadline-checker ({roster_label, check_date, clients:[{client_id, name, age_in_2026, account_type: own_trad_ira|401k|roth_ira|inherited_trad_ira, prior_dec31_balance, divisor, custodian_required_amount, distributions:[{amount, kind: cash|qcd, from_account}], first_rmd_year, still_working, over_5pct_owner, plan_allows_delay, inherited_owner_death_year, owner_died_on_or_after_rbd}]}) + daily Schedule (07:00, demo roster until a real roster feed is connected). Deterministic Code in integer cents: Ayesha 75, $492,000 / 24.6 = $20,000 required, $12,000 cash + $5,000 QCD taken, SHORTFALL $3,000 due 31 Dec; Chen inherited IRA (owner died 2022 after RBD, empty by 31 Dec 2032) required $8,400, $6,000 from inherited IRA counts, $2,400 from his OWN IRA does NOT count, SHORTFALL $2,400; total Dec-31 shortfall $5,400, excise $1,350 at 25% / $540 at 10% corrected; Bilal first RMD $265,000 / 26.5 = $10,000 due 1 Apr 2027, separate with double-RMD warning, never a Dec-31 shortfall; traps $0: Dana Roth IRA owner (no lifetime RMD), Eli still working non-5% owner plan allows delay ($9,000 deferred); Farah balance missing = UNKNOWN separate, never guessed. AI (Groq) drafts the advisor brief ONLY when a Dec-31 shortfall exists, only from verified numbers; clean/trap/unknown-only rosters get the deterministic report, brief=null. No distribution placed, not tax advice; CPA/advisor review required."""


def switch_rule(status, field="status"):
    return {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "",
                        "typeValidation": "loose", "version": 2},
            "conditions": [{
                "id": str(uuid.uuid4()),
                "leftValue": "={{ $json." + field + " }}",
                "rightValue": status,
                "operator": {"type": "string", "operation": "equals"},
            }],
            "combinator": "and",
        },
        "renameOutput": True,
        "outputKey": status,
    }


def node(name, ntype, version, x, y, params, extra=None):
    n = {"id": nid(), "name": name, "type": ntype, "typeVersion": version,
         "position": [x, y], "parameters": params}
    if extra:
        n.update(extra)
    return n


def build():
    nodes = [
        node("README Note", "n8n-nodes-base.stickyNote", 1, 0, 0,
             {"color": 4, "content": STICKY, "height": 400, "width": 680}),
        node("Daily Schedule (07:00 demo)", "n8n-nodes-base.scheduleTrigger", 1.2, 0, 460,
             {"rule": {"interval": [{"field": "cronExpression",
                                     "expression": "0 7 * * *"}]}},
             {"notes": "Daily RMD deadline check 07:00. Runs the labelled demo client roster until a real roster feed is connected; live rosters arrive on the webhook."}),
        node("Roster Webhook", "n8n-nodes-base.webhook", 2, 0, 680,
             {"httpMethod": "POST", "options": {}, "path": WEBHOOK_PATH,
              "responseMode": "responseNode"},
             {"notes": "POST one client roster here (JSON): {roster_label: 'Client roster', check_date: '2026-12-30', clients: [{client_id: 'C1', name: 'Ayesha', age_in_2026: 75, account_type: 'own_trad_ira', prior_dec31_balance: 492000, divisor: 24.6, distributions: [{amount: 12000, kind: 'cash', from_account: 'own_ira'}]}, ...]}. Missing balance/divisor/inherited facts = UNKNOWN, never guessed. No distribution placed, not tax advice; CPA review required.",
              "webhookId": WEBHOOK_ID}),
        node("Validate Roster", "n8n-nodes-base.code", 2, 280, 560,
             {"jsCode": VALIDATE_JS}),
        node("Check RMD Deadline", "n8n-nodes-base.code", 2, 520, 560,
             {"jsCode": CHECK_JS}),
        node("Route by Status", "n8n-nodes-base.switch", 3.2, 760, 560,
             {"mode": "rules",
              "rules": {"values": [switch_rule("SHORTFALL"),
                                   switch_rule("MET"),
                                   switch_rule("FIRST_RMD"),
                                   switch_rule("NOT_DUE"),
                                   switch_rule("UNKNOWN")]},
              "options": {"fallbackOutput": "extra",
                          "renameFallbackOutput": True,
                          "fallbackOutputKey": "UNKNOWN"}}),
        node("Merge Clients", "n8n-nodes-base.merge", 3, 1000, 560,
             {"mode": "append", "numberInputs": 6, "options": {}}),
        node("RMD Totals Check", "n8n-nodes-base.code", 2, 1240, 560,
             {"jsCode": TOTALS_JS}),
        node("Route by Verdict", "n8n-nodes-base.switch", 3.2, 1480, 560,
             {"mode": "rules",
              "rules": {"values": [switch_rule("DETERMINISTIC", "brief_route"),
                                   switch_rule("AI_BRIEF", "brief_route")]},
              "options": {"fallbackOutput": "extra",
                          "renameFallbackOutput": True,
                          "fallbackOutputKey": "AI_BRIEF"}}),
        node("AI Advisor Brief Draft", "@n8n/n8n-nodes-langchain.agent", 3.1, 1720, 300,
             {"promptType": "define", "text": DRAFT_PROMPT,
              "options": {"systemMessage": "You draft a short advisor/client reminder brief for one flagged client roster, only from the verified numbers and lists given. Shortfall list only for Dec-31 amounts due; first-RMD and unknown clients are separate, unknown with no amount; not-due traps are $0 due. Never say any distribution was placed; never give tax advice; a CPA or advisor must review before any distribution; never invent numbers. Return ONLY the JSON object - no markdown, no fences, no extra commentary."}}),
        node("Parse Brief", "n8n-nodes-base.code", 2, 1960, 300,
             {"jsCode": PARSE_JS, "mode": "runOnceForEachItem"}),
        node("Merge Results", "n8n-nodes-base.merge", 3, 2200, 560,
             {"mode": "append", "numberInputs": 2, "options": {}}),
        node("Build RMD Report", "n8n-nodes-base.code", 2, 2440, 560,
             {"jsCode": BUILD_REPORT_JS}),
        node("Respond — RMD Check", "n8n-nodes-base.respondToWebhook", 1.1, 2680, 560,
             {"respondWith": "text",
              "responseBody": "={{ JSON.stringify($json) }}",
              "options": {"responseHeaders": {"entries": [
                  {"name": "Content-Type", "value": "application/json; charset=utf-8"}]}}}),
        node("Log Run Summary", "n8n-nodes-base.code", 2, 2920, 560,
             {"jsCode": LOG_JS}),
        node("Groq Chat Model", "@n8n/n8n-nodes-langchain.lmChatGroq", 1, 1720, 60,
             {"model": "openai/gpt-oss-120b",
              "options": {"temperature": 0.3, "maxTokensToSample": 8000}},
             {"credentials": {"groqApi": {"id": GROQ_CREDENTIAL_ID, "name": "Groq account"}}}),
    ]

    connections = {}
    for src, dst, inp in [
        ("Daily Schedule (07:00 demo)", "Validate Roster", 0),
        ("Roster Webhook", "Validate Roster", 0),
        ("Validate Roster", "Check RMD Deadline", 0),
        ("Check RMD Deadline", "Route by Status", 0),
        ("Merge Clients", "RMD Totals Check", 0),
        ("RMD Totals Check", "Route by Verdict", 0),
        ("AI Advisor Brief Draft", "Parse Brief", 0),
        ("Parse Brief", "Merge Results", 0),
        ("Merge Results", "Build RMD Report", 0),
        ("Build RMD Report", "Respond — RMD Check", 0),
        ("Respond — RMD Check", "Log Run Summary", 0),
    ]:
        connections.setdefault(src, {"main": [[]]})
        connections[src]["main"][0].append({"index": inp, "node": dst, "type": "main"})
    connections["Route by Status"] = {"main": [
        [{"index": i, "node": "Merge Clients", "type": "main"}] for i in range(6)
    ]}
    # DETERMINISTIC (all met / traps / first-RMD /
    # unknown-only, no Dec-31 shortfall) skips the AI:
    # brief stays null, next_step carries the action.
    # AI_BRIEF (Dec-31 shortfall exists) and fallback go
    # to the AI draft.
    connections["Route by Verdict"] = {"main": [
        [{"index": 1, "node": "Merge Results", "type": "main"}],
        [{"index": 0, "node": "AI Advisor Brief Draft", "type": "main"}],
        [{"index": 0, "node": "AI Advisor Brief Draft", "type": "main"}],
    ]}
    connections["Groq Chat Model"] = {"ai_languageModel": [
        [{"index": 0, "node": "AI Advisor Brief Draft", "type": "ai_languageModel"}],
    ]}

    return {"id": WORKFLOW_ID, "active": True, "connections": connections,
            "name": WORKFLOW_NAME, "nodes": nodes, "pinData": {},
            "settings": {"executionOrder": "v1"}}


if __name__ == "__main__":
    wf = build()
    out = "/home/hatch/workspace/projects/ai-rmd-deadline-checker/rmd.json"
    with open(out, "w") as f:
        json.dump(wf, f, indent=1, ensure_ascii=False)
    print("wrote", out, "nodes:", len(wf["nodes"]), "id:", wf["id"])
    print("webhookId:", WEBHOOK_ID)
