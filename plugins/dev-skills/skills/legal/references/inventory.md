# Audit inventory — exhaustiveness by enumeration

Load at the start of every audit, before any analysis. Completeness must come from a mechanical inventory, never from the reviewer's attention: two audits of the same SHA must find the same gaps.

## 1. Rule

Build the inventory by running one enumeration per family below (adapt the command to the stack; record the exact command used). Each row: `item`, `evidence` (`file:line` or command output), `covering` (document + locus of the sentence that covers it, or `uncovered`), `status` (`covered | uncovered | exempt | blind-spot`). Then:

- A **finding on silence** (T2) comes only from an `uncovered` row. Reviewer intuition about "what else could be missing" is not a source of findings.
- The audit is **complete** when every row is `covered`, has a finding, or is a named blind spot (probe could not run). The report states the row counts per family.
- Rows exempt by regime (strictly necessary cookie, interface preference never sent to the server) are `exempt` with the reason; a missing individual line for an exempt item is deferred unless it is a cookie or the value is sent to the server.

## 2. Families and generic commands

Run from the project root, exclude `node_modules`, build output and vendored code. Adapt: find the stack's routing, ORM and client entry points first (`package.json`, `pyproject.toml`, `Gemfile`, `go.mod`, `composer.json`), then substitute the patterns.

| Family | What to list | Generic commands (examples, substitute per stack) |
|---|---|---|
| E1 public/unauthenticated endpoints and pages + the personal fields they return | every route reachable without a session, with the serializer/response fields | Django/DRF: `rg -n "AllowAny\|permission_classes\s*=\s*\[\]\|authentication_classes\s*=\s*\[\]" -g '*.py'` then read each view's serializer fields; Express/Nest: `rg -n "router\.(get\|post)\|@(Get\|Post)\(" -g '*.{js,ts}'` minus routes behind an auth middleware; Next.js: `find . -path '*/app/*' \( -name route.ts -o -name page.tsx \)`; Rails: `rg -n "skip_before_action :authenticate" app`; Laravel: routes outside the `auth` middleware group. Cross with a headless `curl` of each public GET when the app can run. |
| E2 personal-data columns | every model/table column holding personal data | Django: `rg -n "models\.(Email\|Char\|Text\|IP\|Image\|File)Field" -g 'models*.py'`; SQL: `rg -n "CREATE TABLE" -g '*.sql'`; Prisma/SQLAlchemy/ActiveRecord: schema files; flag names, e-mail, phone, address, IP, birth date, free text, media, identifiers, device data, anything linking to a person |
| E3 cookies and browser storage | every cookie and storage key written | `rg -n "document\.cookie\|set_cookie\|Set-Cookie\|localStorage\|sessionStorage\|indexedDB\|cookies\(\)\.set" -g '!node_modules'`; framework settings (`SESSION_COOKIE_*`, `CSRF_COOKIE_*`, `next-auth`); a headless first-visit run listing cookies and storage when possible |
| E4 third-party hosts | every host contacted by the browser or the server | browser: `rg -no "https?://[a-zA-Z0-9.-]+" -g '*.{html,js,ts,tsx,jsx,vue,css}' \| sort -u` plus `next.config`/CSP headers/`<script src>`/fonts/embeds; server: SDK imports and env var names (`rg -n "STRIPE\|SENTRY\|SMTP\|S3\|OPENAI\|SENDGRID\|MAILGUN\|TWILIO\|AWS_\|GCP_" -g '!node_modules'`), outbound HTTP calls (`requests\.\|httpx\.\|fetch(\|axios`) |
| E5 retention and purge jobs | every scheduled or on-delete purge/anonymisation and the duration it enforces | `rg -n "beat_schedule\|crontab\|@Cron\|schedule\.\|cron:" -g '!node_modules'`; `rg -n "delete\(\)\|anonymi[sz]e\|purge\|expire\|retention\|ttl" -g '!node_modules'`; DB TTL/`expires_at` columns; log rotation config |
| E6 money, limits, prices | every payment flow, price, quota, limit or rule stated in the texts or enforced in code | billing SDK flows and plan fixtures (E4 hits for payment providers), `rg -n "price\|plan\|quota\|limit\|trial\|refund\|prorat" -g '!node_modules'`, the numbers stated in the published texts matched one-to-one against the constants |
| E7 e-mails and notifications sent | every message the product sends (account, transactional, marketing, push, in-app) | `rg -n "send_mail\|EmailMessage\|sendMail\|nodemailer\|mailer\|webpush\|push_notification" -g '!node_modules'`; template directories (`templates/**/email*`, `emails/`) |
| E8 consent points | every place consent or acceptance is asked or recorded | `rg -n "consent\|accepted_at\|agree\|terms_accepted\|checkbox.*(accept\|consent)" -g '!node_modules'`; acceptance tables; signup and checkout forms |

Add a family when the project has a feature the table does not cover (e.g. webhooks sent to user-chosen destinations, file uploads, public APIs): the principle is enumeration by pattern, not by memory.

## 3. Matching and the stored inventory

Match each row to the sentence of the published text that covers it (search the document text by the item's category and name; read the candidate sentence, do not match on keyword alone). Record the match as `covering: <doc> :: <locus>`.

Store the inventory beside the report as `.claude/legal/inventory.yml`:

```yaml
generated_at: { sha: <SHA>, date: 2026-01-01 }
rows:
  - { id: E1-004, family: E1, item: "GET /api/teams/<id>/members (unauthenticated)", evidence: "api/views.py:88", fields: [name, email], covering: uncovered, status: uncovered }
  - { id: E3-001, family: E3, item: "cookie sessionid", evidence: "settings.py:41", covering: "cookies :: strictly-necessary", status: covered }
```

The next audit **regenerates** the inventory by the same commands and works on the **difference**: rows unchanged (same evidence, same covering sentence unchanged) are `carried`; new or changed rows are analysed. A row that exists in the regenerated inventory with evidence older than the previous inventory's `sha` but is absent from the previous inventory is `missed-earlier` (the previous audit's enumeration or the commands were incomplete: say which command now catches it).
