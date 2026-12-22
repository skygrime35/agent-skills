# Detection probes (Phase 0, all modes)

Contents: 1 Substrate · 2 Version constants · 3 Features · 4 Dormant integrations · 5 Corpus inventory · 6 Runtime capabilities · Synthesis rule

Each probe yields either a **verified fact** (with the evidence path/output that proves it) or an **explicit unknown** recorded as such. A probe result never becomes a plausible-sounding sentence. Run probe families as parallel `haiku-quick` agents; the main loop synthesizes.

Placeholders: `PROJECT_ROOT` = `--project` or cwd. All probes are read-only.

## 1. Substrate — where does legal text live?

Try in order; multiple hits are possible (record all, mark the primary):

```
# MDX route groups (app-router style legal route group)
find PROJECT_ROOT -name 'content.*.mdx' -not -path '*/node_modules/*' | grep -iE '\(legal\)|mentions|cgu|cgv'
# i18n JSON keys (message catalogs, one JSON file per locale)
for f in $(find PROJECT_ROOT -path '*/node_modules' -prune -o \( -path '*messages*' -o -path '*locales*' -o -path '*i18n*' \) -name '*.json' -print); do jq -r 'paths(..; type=="object") | join(".")' "$f" 2>/dev/null | grep -m1 '^legal$' && echo "HIT $f"; done
# plain markdown / templated HTML
rg -li 'mentions légales|conditions générales' PROJECT_ROOT --glob '*.{md,mdx,html,vue,svelte}' -g '!node_modules'
# text written inline in code (component or template, no content file)
rg -li 'mentions légales|conditions générales|politique de confidentialité|privacy policy|terms of service' PROJECT_ROOT --glob '*.{tsx,jsx,vue,svelte,py,html,erb,twig}' -g '!node_modules'
```

A hit on "legal", "terms", "cgu" or "cgv" counts only with **document context**: a heading, a route or page title, a document body of prose, a version constant tied to a document. Identifiers such as a `legal.ts` listing game moves, a `terms` variable in a math or search module, or `legal` in `isLegalMove` are not legal documents; record them as rejected hits, not corpus.

Record: `substrate.kind` (`mdx-routes` | `i18n-json` | `markdown` | `inline-code` | `none`; `inline-code` = the document text lives in a component or template next to other code), `substrate.paths` (per locale or glob), `substrate.key_prefix` (i18n only), `substrate.locales` + `substrate.authoritative_locale` (from i18n config, `next-intl` setup, or an explicit primacy clause in the texts), `substrate.archive` (an `archive/` dir with version snapshots), `substrate.versioning_doc` (search `AGENTS*/`, `docs*/`, `DOCS*/` for a legal-versioning procedure file). Also record `law_profile.access`: `public`, `gated(<mechanism>)` (auth wall on every route, basic auth, IP allowlist, private network) or `unknown`; a gated site does not trigger the public-site documents (mentions légales, cookie page) until the project says otherwise. `none` ⇒ blank regime: build will propose a substrate fitting the stack and ask.

## 2. Version constants + consent machinery

```
rg -n 'LEGAL_VERSION|CGV_CURRENT_VERSION|CGU_VERSION|LEGAL_VERSIONS|legal_version' PROJECT_ROOT -g '!node_modules' -g '!*.lock'
rg -ln 'ConsentLog|consent_log|cgu_accepted_at|cgv_accepted_at|accepted_at.*version' PROJECT_ROOT -g '!node_modules'
rg -n '"version"|lastUpdate|derniere_mise_a_jour|Dernière mise à jour' <substrate files> | head -20
```

Record: every `version_refs` entry — `{doc, ref: file, extract: constant-or-key}` — including the **in-text** version strings inside the published docs themselves. Paired constants (frontend + backend for the same doc) are the highest-value entries: they are V1's raw input. Also record whether **acceptance machinery** exists (recorded acceptance with version, blocking prompt, constant compared at login/checkout): `acceptance` is not offered without it (`churn.md` §9). Also record consent-proof machinery (append-only tables, snapshot fields, re-acceptance banners) — build step B4's gate must state the re-consent consequence, which only exists if this machinery does.

## 3. Legally relevant features (each with `confidence: high|low` + evidence)

| Feature | Probe sketch | Legal consequence if present |
|---|---|---|
| payments / subscriptions | `rg -l 'stripe|paddle|lemonsqueezy' PROJECT_ROOT` + billing app dirs + price/plan fixtures | CGV, rétractation, médiateur, 3-click cancel |
| donations | routes/pages `soutenir|don|donate` + Stripe one-shot flows | don qualification, no tax receipt unless eligible |
| accounts / auth | user model, allauth/oauth configs, register routes | CGU, privacy, consent proof, minors floor |
| UGC hosted | upload endpoints, media models (video/image/audio/comment) | DSA notice&action, UGC license, LCEN takedown |
| minors | age fields, birth-date validation, age checkboxes, CGU age clauses | 15+ floor (art. 45 LIL), AIPD trigger, wording level |
| AI processing | `rg -l 'gemini|openai|anthropic|mistral' PROJECT_ROOT` + consent gates | disclosure in privacy, consent basis, transfer |
| trackers / cookies | `rg -l 'matomo|gtag|analytics|posthog|plausible|hotjar|pixel'` in the client code + cookie-consent components + what is actually set on first visit | banner regime vs no-banner regime (art. 82 LIL) |
| giveaways / concours | `rg -li 'giveaway|concours|tirage|lot|prize'` models + draw logic | règlement de jeu-concours if prizes are real |
| transactional email | SMTP config, email templates, marketing-send code (`rg -l 'newsletter|campaign'`) | L34-5 CPCE opt-in only if marketing exists |
| ads / sponsored | ad/encart apps, `rel="sponsored"`, mention_legale fields | transparency of commercial content |

Feature facts the code cannot settle (are giveaway prizes real? is a user population under 15 actually served?) become **questions**, never assumptions.

## 4. Dormant integrations (wired but disabled)

```
rg -n 'RECAPTCHA|GTM_ID|GA_MEASUREMENT|SENTRY_DSN|PIXEL_ID' PROJECT_ROOT --glob '!node_modules' -g '!*.lock'
```

For each hit where the key/flag is empty or the loader is behind an env guard: record under `features.dormant` with its **activation consequence** in one sentence (e.g. "activation ⇒ third-party `_GRECAPTCHA` cookie ⇒ consent banner mandatory, breaks the art. 82 LIL no-banner regime"). Dormants are flagged, proposed as `checks:` candidates, **never activated**.

## 5. Corpus inventory + rot scan

```
# existing legal docs and their word counts / locales
# placeholders in published text
rg -n 'À COMPLÉTER|A COMPLETER|TO COMPLETE|POR COMPLETAR|AUSZUF|TODO|XXX|lorem|en cours de désignation' <substrate files>
# prior audits + their finding-ID sequences (harvest, never re-mint)
rg -l 'Criticité|Severity|P0|finding' PROJECT_ROOT --glob '*audit*' --glob '*legal*' --glob '*.md' -g '!node_modules' 2>/dev/null
rg -o '\[[A-Z]+-[A-Z0-9]+-[0-9]+\]' <those files> | sort -u
# binding project conventions (language, emoji ban, anti-TODO CI, LOC caps)
head -80 PROJECT_ROOT/AGENTS.md PROJECT_ROOT/CLAUDE.md 2>/dev/null
# E2E legal invariants (cookie-banner tests, legal-page smoke tests, guard tests)
rg -ln 'cookie_banner|no_cookie|legal|cgu|consent' PROJECT_ROOT --glob '**/*test*/**' --glob '**/*.{test,spec}.*' -g '!node_modules' 2>/dev/null | head
```

Record: corpus inventory (doc → locales present), placeholder hits (V3 input), the project's existing finding-ID registry and highest sequence numbers per `DOMAIN-TOPIC` (audit reuses IDs for persisting issues and continues sequences — it never re-mints), binding conventions build must respect, guard tests (V5 input) with the exact command that runs each.

## 6. Runtime capabilities

```
ls ~/.claude/agents/ 2>/dev/null        # optional probe; the authoritative list is the agent types the Agent tool offers
```

Missing agent types (compare with the Agent tool's offered types) ⇒ fall back to the Agent tool's `model` parameter + session-default effort, and say so in the run plan. Also confirm `jq`, `rg`, `python3` availability — a missing tool downgrades the affected checks to BLIND SPOT, never silently to pass.

## Synthesis rule

The Phase 0 output is a **profile**: substrate, version_refs, features (+dormants), corpus inventory, conventions, guard tests, prior-audit ID registry, capability set — each entry either evidence-backed or `confidence: low` and queued for the confirmation salvo. Drift vs the stored `.claude/legal.yml` follows the config doctrine (structural fields refresh with a report; human-authored fields — `quirks`, `accepted_risks`, `origin: human` checks — show diff and ask).
