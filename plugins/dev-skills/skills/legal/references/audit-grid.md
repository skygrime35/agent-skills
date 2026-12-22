# Audit grid — checks, finding taxonomy, report contract

Contents: 0 Output contract · 1-9 Domain grids (IDENT, CONSO, RGPD, COOK, DSA, IP, FISC, JEUX) · 10 META cross-cutting checks · 11 Report skeleton

## 0. Output contract

Findings are emitted in `${user_config.legal_report_language}` (auto = the user's conversation language, fallback en), in the project's existing audit style when one exists (harvested in Phase 0), else this canonical block:

```markdown
### [CONSO-MED-01] Consumer mediator (médiateur) published without an active membership agreement
- **Severity**: **HIGH (P1)**
- **Threshold**: T2 silent — the product really sends content to a processor the policy does not name (or: T1 false | T3 law <article, source> | T4 product change <commit> | n/a (no text edit), for fix-code, fix-doc (internal project document), add-check, register-gap, ask-professional; when a T1/T2 fact is fixed by code, the threshold is n/a and the underlying reason goes in What)
#### What
<one paragraph: the fact, plainly>
#### Where
<file:line paths, URLs, DB tables — the evidence>
#### Why
<legal basis from knowledge-base entry + concrete sanction/risk>
#### Remediation
<the minimal fix + effort estimate; a code change that makes the text true comes before a text edit>
```

**ID rules.** Format `DOMAIN-TOPIC-NN`. Before minting, search the project's harvested ID registry (prior audits, legal docs): a persisting issue **reuses its existing ID verbatim** (audits become diffable across time); when a persisting issue shrank or several merged into one, keep the **oldest** ID and list the absorbed ones in `supersedes: [ID, ...]` (block field and trailer); a new issue **continues the sequence**, never re-assigns a used ID to a different fact.

**Severity ladder.** An entry-specific severity in `knowledge-base.md` overrides the generic ladder below. The grid severities are **defaults**: a context downgrade (or upgrade) is allowed when its reason is written in the finding (`Severity` line); the original grid value stays visible. A site whose mandatory identity fields are all placeholders while live counts as an **absent** page. P0 = active legal exposure (obligation missing while paid production runs — e.g. registre placeholders with Stripe live). P1 = obligation missing, latent exposure with a named sanction (no règlement de jeu; médiateur announced but unsigned at payment opening). P2 = formal non-compliance / mechanical incoherence (version desync, locale parity, placeholder unregistered, doc silent on an actual processing). P3 = preventive / quality / wording (wording-only items are deferred, not findings) (a dormant reCAPTCHA one flag from breaking the cookie regime ships as P3 + a proposed `checks:` entry + a quirk line).

**Threshold rule.** Every finding that proposes a text edit carries `Threshold: T1|T2|T3|T4` with its evidence (`references/churn.md` §1). No reason => no finding: the item goes to `deferred:` and is listed in the report's Deferred section. Severity is never raised to pass the threshold. Findings on `frozen:` passages need code/law evidence since `validated_at`, else they are dropped to "Already validated". A finding about something that already existed at the previous audit is tagged `missed-earlier`. A finding marked `applied` whose fact comes back keeps the same ID and is tagged `reopened`, citing the regressing commit; it is not `missed-earlier`.

**Evidence rule.** No finding without evidence — a `file:line`, a probe output, or a dated official source. Wave-4 arbitration kills anything that lacks it.

**Realignment (no finding).** When a gap's `placeholder` changed only typographically in the published text (case, punctuation, spaces), the audit rewrites the register entry to the published text and says so in one line. A detected check whose probe points to a renamed locus is rewritten the same way. Anything beyond typography is a finding.

**Risk decisions found in project docs.** A decision to accept a risk written in the project's docs but absent from `accepted_risks:` is listed as `pending registration` whatever `legal_risk_appetite` says, with its severity kept visible, and asked once for registration (confirm, then record); it is never re-litigated as a finding in the meantime.

**Carried rows.** After a treated audit with a large delta, a grid row whose evidence paths have no commit since that audit is `carried` with its previous result and not re-analysed; the report prints the carried list (row, previous result, audit date).

**Re-probe.** An `applied` finding of the previous report is re-probed when it has an executable check or when its evidence paths changed since treatment (a failure is `reopened`); the others are `carried` and listed. A numeric mismatch with no effect on price, rights or data is deferred (`inventory.md` §2 E6), not a finding. A `checks:` entry with no executable command is a BLIND SPOT, never OK: the audit proposes an executable one.

**Accepted risks.** A finding matching an `accepted_risks:` entry is **not** emitted in the main P0–P3 list. It appears only in the dedicated "Accepted risks" section: ID, decision, date, rationale, original severity — plus a ⚠ re-open line **only if** context changed since acceptance (preprod → paid prod; feature scope grew; `review_after` passed). Everywhere outside audit (verify, build, interview) these are silent (WAIVED).

**Disclaimer.** Every report opens with this disclaimer, in the report language (auto = conversation language, fallback English): "This document is an analysis generated by an assistance tool. It is not legal advice and must be reviewed by a legal professional before any binding decision." (French version when the report language is `fr`: « Ce document est une analyse générée par un outil d'assistance. Il ne constitue pas un conseil juridique et doit être relu par un professionnel du droit avant toute décision engageante. ») Published customer-facing pages never carry this disclaimer.

**`professional_referral`** (`${user_config.legal_professional_referral}`, overridable in `.claude/legal.yml`): `ask` (default) emits the findings below. `professional_referral` may also be a map per profession (`lawyer`, `ip_counsel`, `accountant`: each `ask` or `never`). `never` = the owner decided against professional review: emit no `ASK-A-PROFESSIONAL` finding; give the skill's best analysis for the point, mark it "unreviewed by a professional, uncertain on <what>", and list the residual uncertainty once in Blind spots. The disclaimer stays.

**ASK-A-PROFESSIONAL findings** (when `ask`) name the professional (consumer-law lawyer (avocat), industrial-property counsel (conseil en propriété industrielle), association accountant (expert-comptable associatif)) and the precise question to bring — never a generated answer.

## 1–9. Domain grids

Each row: verifiable question · how to verify · KB entry · default severity · ID stem. Verify-grid results (audit work package 1) feed SYNC-* findings directly.

### IDENT — legal notices (mentions légales)
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Page exists (all-placeholder identity on a live site = absent), linked from every page footer? | rg footer component; route exists | IDENT-1 | P0 | LCEN-MENTIONS |
| Contains dénomination, forme, siège, SIRET, contact, directeur de la publication, hébergeur (name+address+phone)? | field-by-field read of the published page | IDENT-1 | P1/field | LCEN-MENTIONS |
| Publisher phone present (or consciously waived)? | read + `accepted_risks` | IDENT-1 | P1 | LCEN-MENTIONS |
| B2C: TVA mention + médiateur identity present? | read | IDENT-2, CONSO-6 | P1 | LCEN-MENTIONS |

### CONSO — CGV & selling mechanics
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| CGV exist for every paid offer, accepted at checkout (unticked box, logged)? | checkout flow code + consent tables | CONSO-1 | P0 | CONSO-CGV |
| Withdrawal clause: 14 j, how to exercise, model form, immediate-start mechanics (prorata L221-25 or waiver L221-28)? | CGV read + refund path in code | CONSO-2 | P0/P1 | CONSO-RETRACT |
| Order button = « commande avec obligation de paiement » (all locales)? | rg checkout component + i18n keys | CONSO-3 | P1 | CONSO-BTN |
| Cancellation ≤3 clicks from account, CGV clause matches the real flow? | trace the cancel route; E2E if present | CONSO-4 | P1 | CONSO-RESIL |
| Commitment period ⇒ Chatel notice implemented? | billing code + email templates | CONSO-4 | P1 | CONSO-CHATEL |
| Médiateur named AND convention actually signed (ask — never assume from the published text)? | read + ASK | CONSO-6 | P1 | CONSO-MED |
| Prices TTC, trial→paid conversion (date, amount) disclosed before card entry? | pricing page + checkout | CONSO-5, FISC-1 | P1 | CONSO-PRIX |

### RGPD — data protection
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Privacy policy covers every art. 13/14 item; every ACTUAL processing named (AI included)? | policy read × evidence from work package 2 | RGPD-1 | P1 | RGPD-INFO |
| Registre art. 30 exists, matches the policy 2-way, no placeholders? | registre read × policy diff | RGPD-2 | P0 if paid prod | RGPD-REGISTRE |
| Every third-party processor has a DPA + transfer basis recorded? | registre × detected processors | RGPD-1 | P2 | RGPD-SOUSTRAIT |
| Rights implemented: export (art. 20), deletion (art. 17) with real purge/anonymization, and the docs promise only what runs? | code: routes, crons, tasks | RGPD-6 | P1 | RGPD-DROITS |
| Retention durations declared AND enforced by a purge job each? | policy × cron/task inventory | RGPD-6 | P1 | RGPD-CONSERV |
| Minors: age floor enforced at signup, matches the CGU claim, wording readable at 15? | signup code + CGU | RGPD-5 | P1 | RGPD-MINEURS |
| AIPD done or screening documented when 2+ EDPB criteria met (minors, AI, video of people)? | ask + docs | RGPD-3 | P1 | RGPD-AIPD |
| Minimisation: each collected or kept field (library defaults included: IP, user agent, raw payloads) needed for a stated purpose, with a retention? | E2 inventory rows × purposes in the policy | RGPD-1, RGPD-6 | P2 | RGPD-MINIM |
| Consent proof: versioned, timestamped, append-only? | models/tables | RGPD-4 | P2 | RGPD-PREUVE |

### COOK — cookies & trackers
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Enumerate cookies/storage actually set on first uncontested visit — every one exempt, or a compliant banner shown? (interface-preference storage that is never sent to the server may be described by category in one line; cookies, server-read storage and any other purpose are listed individually, each with its source or stated uncertainty) | code probe / headless run × cookies page | COOK-1/2 | P1 | COOK-REGIME |
| Cookie info page lists each cookie, purpose, duration — and matches reality? | page read × enumeration | COOK-1 | P2 | COOK-INFO |
| Dormant trackers one flag from breaking the regime — guarded by a test/check? | `features.dormant` × `checks:` | COOK-1 | P3 | COOK-LATENT |

### DSA — UGC & moderation
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Electronic notice mechanism capturing art. 16 fields, reachable without an account? | report form/route fields | DSA-1 | P1 | DSA-HEBERGEUR |
| Statement of reasons (art. 17) sent on moderation decisions, as the CGU promise? | moderation code + templates | DSA-1 | P2 | DSA-MOTIV |
| T&C describe moderation policy in clear language (art. 14), child-appropriate if minors? | CGU read | DSA-1 | P2 | DSA-CGU |
| Contact points published (authorities + users)? | mentions/CGU read | DSA-1 | P2 | DSA-CONTACT |

### IP — marks & content rights
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Product name cleared against INPI; known conflicts tracked with a decision? | ask + docs; INPI web check if never done | IP-1 | P2 | IP-MARQUE |
| UGC license clause: non-exclusive, purpose-bound, duration-bound; uploader warrants third-party rights (image rights)? | CGU read | IP-2 | P2 | IP-UGC |

### FISC — structure & tax mentions
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Invoices/CGV carry the exact franchise mention, no TVA line anywhere? | invoice templates / Stripe tax config | FISC-1 | P1 | FISCAL-ASSO |
| Association: commercial revenue vs non-lucrativité status reviewed (threshold watch)? | ask + revenue estimate | FISC-1 | ASK-A-PROFESSIONAL | FISCAL-ASSO |

### JEUX — prize draws (giveaways)
| Q | Verify by | KB | Sev | Stem |
|---|---|---|---|---|
| Each real-prize giveaway has a règlement (published or linked at announcement)? | corpus + ask + draw code | JEUX-1 | P1 | JEUX-REGL |
| Free entry preserved (no payment required to win) — gambling boundary intact? | draw eligibility code | JEUX-1/2 | P0 | JEUX-FRONTIERE |
| Minors can win ⇒ parental authorization for prize delivery handled? | règlement + flow | JEUX-1 | P2 | JEUX-MINEURS |

## 10. META — cross-cutting checks (the differentiator)

- **META-1 Promises vs implementation.** Extract every operational commitment from the published French docs ("in 3 clicks", "within X days", "deleted after N", "refunded pro rata", "you can export", "reasoned decision" — as phrased in the published text, e.g. French « en 3 clics », « sous X jours ») → find the code counterpart (route, cron, task, guard test). Promise without code = **P1** (pratique commerciale trompeuse); code without promise = P3 (document it).
- **META-2 Placeholder scan.** V3 output, escalated: an unregistered placeholder in a LIVE paid product = P1; in preprod = P2 + register entry.
- **META-3 Version/date coherence.** V1 + V6 output as findings (`SYNC-VERSION-*`, `SYNC-DATE-*`).
- **META-4 i18n parity + primacy.** V2 output (`SYNC-I18N-*`) + every translation carries « Seule la version française fait foi » = P2 if missing.
- **META-5 KB staleness.** Any finding resting on a KB entry with `volatility: moving` or `reviewed_at` > 6 months ⇒ web-refresh before emitting as certain, else tag "to re-verify" (blind spot, not a conclusion).

## 11. Report skeleton

```markdown
# Legal audit — <PROJECT> — <YYYY-MM-DD> (SHA <SHORTSHA>)
<disclaimer>
<churn line per document: versions published and re-acceptance prompts over the last 12 months, what the proposed changes would add, missed earlier — references/churn.md §7>
Scope: <scope> · KB: <area: reviewed_at…> · Blind spots: N
## Summary             <5-10 lines, counts per severity, the 3 findings that matter>
## Findings            <P0 → P3, canonical blocks>
## Already validated   <frozen findings dropped: id, doc, version, one line>
## Deferred            <deferred: queue, one line per entry; no edit, no prompt>
## Accepted risks      <from accepted_risks; ⚠ only on context change / review_after>
## Persisting findings  <open findings carried from the previous report: id, severity, since, status>
## Blind spots         <what was NOT verified and what that means>
## Open gaps           <from gaps:, each with what unblocks it>
## Verdict             "Compliant on the verified scope" only with no P0/P1 finding and a complete inventory (an inventory with unprobed rows makes the verdict `PARTIAL`, `inventory.md` §1b); otherwise "Not compliant on the verified scope: <ids>". Separately, "No text change needed" when every finding is below the threshold (a statement about the texts, a successful result, no build)
```

Trailer, fenced, machine-readable (build step B1 parses it, build step B6 updates it):

```yaml
treated: none                      # none | partial | full — stamped by build, never by audit
inventory: complete                # complete | partial — missing field counts as partial (inventory.md §1b)
findings:
  - { id: JEUX-REGL-01, severity: P1, threshold: T2, docs: [reglement-jeu], action: create, status: open }
  # supersedes: [OLD-ID-02] on a merged finding; threshold: n/a on fix-code, add-check, register-gap, ask-professional
  - { id: SYNC-VERSION-01, severity: P2, threshold: T1, docs: [cgv], action: fix-constant, status: open }
  # action: create | amend | fix-constant | fix-code | fix-doc | register-gap | add-check | ask-professional
  # status: open (audit writes only this) | applied | skipped | obsolete — updated by build step B6
```

**Finding lifecycle.** The audit emits every finding `status: open` and `treated: none` — it never marks its own work done. After a build consumes the audit, build step B6 writes the outcome back: per finding, `applied` (fix shipped), `skipped` (human said no at the hard gate — stays actionable next time), or `obsolete` (re-verification showed the issue no longer exists); plus a human-readable `## Treatment` section appended to the report (build date, HEAD SHA, one line per finding) and the `treated:` stamp (`partial` if any `open`/`skipped` remains, `full` otherwise). A later build's worklist = `open` + `skipped` findings only — `applied` work is never re-proposed; a `skipped` finding is re-proposed once, and if refused again the human is offered to move it to `accepted_risks:` (decided once) or drop it to the next audit. A `full`-treated audit stops routing to build: the next sensible step is `verify` or a fresh audit.
