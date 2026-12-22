# Churn control — when a published legal text may change

Load in audit (triage of every finding), build (B1, B3, B4) and verify (V9, V10). Purpose: published texts change only for a reason that matters to the reader, only where that reason applies, and users are prompted only as often as the project chose. Long, detailed, precise texts are fine and wanted: this file never asks to shorten, generalise or restructure a text.

Contents: 1 Change threshold · 2 Deferred queue · 3 Frozen validated texts · 4 Code first · 5 Local diffs · 6 Version discipline · 7 Churn line · 8 Exhaustive single pass (+ web skip) · 9 Re-acceptance ladder · 10 Empty result

## 1. Change threshold

A finding may propose a **text edit** only if at least one reason holds, and it names that reason (`threshold:` field, one of the four below, with the evidence):

- **T1 false**: the published text states something the code, the product or the law contradicts.
- **T2 silent**: the text says nothing on a point that matters to the reader's rights, data, money or obligations, and the product really does that thing with the reader's data, money or rights (completeness counts only then; a thing the product does not do is never "missing").
- **T3 law**: the law requires a mention the text lacks (quote the article and the source, per `knowledge-base.md`).
- **T4 product change**: the product really changes a data use, a recipient, a price or a right since the text was last validated.

Wording, style, extra detail, better phrasing, harmonisation and "more complete" are **never** a reason. A finding with no reason is not a P0-P3 finding: it goes to the deferred queue (section 2), at its honest severity (P3 at most; no inflation to make it clear the bar). A finding whose action involves no text edit (`fix-code`, `add-check`, `register-gap`, `ask-professional`, `fix-constant`) is an **ordinary finding**, reported at its severity: the threshold does not apply, its `threshold:` value is `n/a (no text edit)`, and it is never deferred.

## 2. Deferred queue

`deferred:` in `.claude/legal.yml` (schema in `config-schema.md`). Each entry: id, doc, locus, the wanted change, why it is below the threshold, `since`. Deferred items produce **no edit and no prompt**. They ship only inside the next version of that document that is needed anyway (a T1-T4 finding, or a product change), where the build offers them at the hard gate as optional lines, each still mapped to its entry (section 5). An entry whose subject changed or disappeared is dropped at the next audit. The audit report lists the queue in one line per entry, never as findings.

## 3. Frozen validated texts

`frozen:` in `.claude/legal.yml`: one entry per document the owner validated: `doc`, `version`, `validated_at`, `range` (what is hashed), `sha256`, optional `note`. The hash covers **the document's own text only**, never a larger file around it, so an unrelated edit in the same file cannot move it. Commands, run from the project root (`tests/legal/test_frozen_hash.py` exercises them):

- Whole file per document (`mdx-routes`, `markdown`): `range: file`; `tr -d '\r' < <file> | sha256sum`.
- `i18n-json`: `range: {key: [legal, cgv]}`; `jq -S -c 'getpath(["legal","cgv"])' <file> | sha256sum` (sorted keys, compact: key order and whitespace do not matter).
- `inline-code` or several documents in one file: `range: {start: "<unique marker line text>", end: "<unique marker line text>"}`; `awk -v s="<start>" -v e="<end>" 'index($0,s){f=1} f{print} index($0,e){f=0}' <file> | tr -d '\r' | sha256sum`. Markers are text anchors (a heading, a component name, a comment), not line numbers.

**Projects older than `frozen:`.** When a past build's go is recorded (journal or audit trailer `treated`/Treatment section), propose the version that go shipped as a frozen candidate (the owner confirms; `validated_at` = that go's date, hash recomputed from that revision). A superseded version is never proposed as a frozen candidate. Later versions are `unvalidated`, and T4 measures product change from the document's last version, not from the first.

If the document cannot be isolated (no stable marker, text assembled at runtime), the entry carries `range: unisolable`, V10 reports a BLIND SPOT for it (never a FAIL), and the audit's frozen rule relies on the owner's recorded validation date alone. Written only after the owner's explicit go (hard gate, or an explicit "this text is validated"), never by audit.

A later audit may reopen a frozen passage only with **evidence that code or law changed since `validated_at`**: a commit touching the relevant feature after that date, or a knowledge-base entry whose `reviewed_at` is later and whose rule changed. Otherwise the finding is dropped from the findings list and printed in the "Already validated" section (id, document, version, one line). Evidence is cited in the finding (`file:line` or dated source). Reopening is per passage, not per document: the rest of the document stays frozen.

## 4. Code first

Before proposing a text edit for a T1 or T2 finding, ask whether a small code change makes the existing text true (a missing purge job, a missing route, a flag default, a missing guard). If so, the finding's `action` is `fix-code` and the text stays untouched; the text edit is proposed only when the code change is refused or disproportionate (stated). The audit names the code change and its size.

## 5. Local diffs

A change adds or edits **only the passage about the thing that changed**. Every other sentence of the document stays byte-identical: no rewording, no reordering, no harmonising, no reformatting, no renumbering that is not forced by an insertion. Locales are regenerated from the frozen French text for the changed passage only (`substrates.md`).

Every diff hunk traces to a named finding id, deferred entry, or product change. A hunk with no mapping is reverted before the gate. The hard gate prints the mapping table (hunk or line range -> finding/product change -> threshold reason) and the build journal stores it (`.claude/legal/journal.md`, one `hunk:` line per hunk). Verify check V9 (`substrates.md`) compares the last legal commit with that mapping.

## 6. Version discipline

At most **one new version per document per release**. An edit to a version that is not yet published (not deployed, no user recorded against it) **amends** that version: no further bump, no further constant change. A document with no justified hunk gets no version bump, even when its siblings change. Build reads the project's versioning doc at write time as before; this rule only caps how many bumps the build proposes.

## 7. Churn line

Every audit report starts, right after the disclaimer, with one line per document, documents with identical figures grouped on one line (`Churn cgu, cgv: ...`); a document never published (draft only) counts 0 versions and 0 prompts; when the production branch is absent, versions are counted from the archive index and the line says so; with no corpus at all, a single line (`Churn: no published legal text`):

`Churn <doc>: <N> versions published and <M> blocking acceptance prompts in the last 12 months (users prompted: <count per prompt, or unknown>; information campaigns listed apart, not counted); proposed changes would add <n> version(s) and <m> prompt(s); missed earlier: <k>.`

A version is a distinct in-text version value that reached the production branch in the window; a republication under the same number counts as a `revision` (reported as `R revisions`, not as versions). Source: `git log` on the version constants and the doc files, and the project's consent records when readable (otherwise "prompts: unknown (consent records not readable)", a blind spot, never a guess). "Missed earlier" counts findings about something that already existed at the previous audit (feature, data use or text already there): such a finding is tagged `missed-earlier` in the report (an inventory row present before but absent from the previous inventory counts too, `inventory.md` §3); the count is the measure of piecemeal auditing.

## 8. Exhaustive single pass

An audit covers every detected feature and every document of the corpus once, and reports all gaps together, so the next audit does not discover old gaps piecemeal. Work package 8 (arbitration) checks that every row of the grid for every applicable domain has a result (finding, pass, or blind spot) before the report is written; an uncovered row is a blind spot named in the report, not silently skipped. Inventory rows (`inventory.md`) are the unit of completeness. Rows whose feature is absent are recorded together in **one N/A line** (feature list), not row by row. When the required minimum is empty, or the corpus is small and single-substrate, the audit runs inline in one pass (no work-package fan-out).

A web check recorded in a report less than 7 days old counts as fresh. Web research (audit work package 7) is skipped when every knowledge-base entry the findings rest on is `volatility: stable` and under 6 months old. A freshly checked official page that shows no change since the entry's `reviewed_at` counts as confirmed: bump `reviewed_at` and keep the source line, no further research on that entry.

## 9. Re-acceptance ladder

Three levels, cheapest first, chosen **per document** (key `reacceptance:` in `.claude/legal.yml`, plugin option `legal_reacceptance_default` as the default; recommended default `in-app-information`):

1. `silent-fix`: factual correction with no effect on rights, data or money (typo, corrected reference, address update). No prompt, no new acceptance record. Still a version per section 6 only when the project's ritual requires one.
2. `in-app-information`: users are told in the app (banner, notification) what changed, without a blocking acceptance.
3. `acceptance`: users must accept again before continuing. It needs acceptance machinery (a recorded acceptance with version, a blocking prompt, a version constant compared at login or checkout; detection §2). Without it the level is **not offered**: the gate says it is impossible here and names the build cost of adding the machinery as a separate gated change.

What the law says (sources dated 2026-12-22):

- A **privacy policy is information**, not a contract: arts. 12-14 GDPR oblige the controller to inform; they do not require the data subject's acceptance. The Article 29 Working Party transparency guidelines (WP260 rev.01, endorsed by the EDPB, para. 29) require substantive or material changes (a changed purpose, controller or way to exercise rights) to be communicated actively through a channel devoted to the change (email, pop-up...), and say corrections of misspellings or style are not material. So `acceptance` is not legally required for a privacy policy; `in-app-information` is the usual ceiling.
- **Consent** (art. 6(1)(a), art. 7 GDPR) is its own regime, tied to a purpose: the request must be distinguishable from other matters (art. 7(2)) and withdrawable (art. 7(3)). A consent-based purpose is asked **in the feature that needs it**, at the moment of use, never bundled into a general terms re-acceptance.
- A **contract change** (CGU, CGV) binds existing users only per contract and consumer law: clauses letting the professional change unilaterally a contract's duration, characteristics or price are on the French blacklist of unfair terms (art. R212-1 Code de la consommation), other unilateral changes of rights and obligations on the grey list (art. R212-2); source: DGCCRF clauses abusives fiche, consulted 2026-12-22; sub-paragraph numbering not re-verified on Legifrance (403 at consultation): re-verify before quoting numbers. A change that worsens the consumer's position is therefore a case for `acceptance` or a compliant notice with a right to terminate: emit an `ASK-A-PROFESSIONAL` finding (consumer-law lawyer) for the exact mechanism, never a generated clause, subject to `professional_referral` (`audit-grid.md` §0): with `never`, give the skill's best analysis and state its uncertainty instead.

The hard gate (B4) states per document the chosen level and the user-facing cost: "N users will be prompted" (N from consent records or user count; "unknown" if unreadable). The skill never picks a prompting level silently: a document without a `reacceptance:` entry is asked at the gate with the recommended level pre-selected, and the answer is recorded.

## 10. Empty result

An audit whose findings are all below the threshold (all deferred, all already validated, or none) ends with the statement **"no text change needed"** (about the texts; the compliance verdict is separate and follows the P0/P1 rule in `audit-grid.md`). It is a normal and successful result: it proposes no build, no version, no prompt, and routes to `verify`. Never pad a report to avoid it.
