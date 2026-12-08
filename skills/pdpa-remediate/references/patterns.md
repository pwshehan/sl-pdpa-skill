# Fix patterns (framework-agnostic)

Each pattern lists the Act hook, a design, and acceptance checks. Adapt to the project's stack.

## 1. Consent capture and log (Sch. III, s.14)
- Table `consent_records(id, subject_id, purpose, granted bool, text_version, text_hash, source (web/app/api), ip_hash?, created_at)`; append-only. Current state = latest row per (subject, purpose).
- One purpose per checkbox, unticked by default, text separate from terms and in plain language; do not block the service for consent that is not necessary for it (Sch. III(c)).
- Show "you can withdraw at any time" before the user consents (Sch. III(d)).
- Withdrawal endpoint/UI as easy as granting; writes a `granted=false` row and stops the related processing immediately (queue consumers check consent at send time).
- Accept: consent can be shown for any user; withdrawn consent halts marketing/analytics; no pre-ticked boxes.

## 2. Special categories and children (Sch. II)
- Gate collection behind explicit consent or another recorded Sch. II condition.
- Age gate at signup; under 16 requires parent/guardian consent flow (verification method chosen by the business: email confirmation at minimum, stronger for risky processing).
- Separate storage or field-level encryption for special-category columns; restrict read access; exclude from analytics exports.

## 3. Privacy notice (s.11, Sch. V)
- Link at every collection point (signup, checkout, forms, app onboarding, cookie banner).
- Content comes from `pdpa-docs` template: all items (a)-(m). Version the notice and store which version a user saw.

## 4. Data subject request handling (ss.13-18, s.17 as amended)
- Entity `data_subject_requests(id, subject_ref, type [access|withdraw|object|rectify|erase|auto_review], received_at, due_at = received_at + 1 month, extended_until (max received_at + 3 months), extension_notice_sent_at, status, decision [granted|refused], refusal_reason, refusal_ground (s.17(2)), appeal_notice_sent_at, handled_by, closed_at)`.
- Business rules: due date is one month; an extension is allowed only with a reason and notice before the first month ends, total not above three months; refusal needs reasons (unless law forbids) and an appeal-to-Authority notice; no fee unless the Authority later allows one; record refusal reasons for the Authority (s.17(3)).
- Alerts at day 21 and day 28 of the first month; dashboard of open requests.
- Identity verification step (s.17(4)); representative flows for guardian, court-appointed guardian, written authorisation, heir within ten years of death (s.17(5)).
- Access (s.13): export in a common machine-readable format plus the Schedule V information.
- Rectification (s.15): edit flow; propagate to caches, search indexes, downstream processors.
- Erasure (s.16): hard delete or irreversible anonymisation across DB, object storage, search, caches, analytics; queue deletion in processors (s.22(1)(d)); define the backup rotation policy and document it; keep only data a law requires (record the legal basis).
- Automated-decision review (s.18): human-review queue for solely-automated decisions with irreversible, continuing impact.

## 5. Retention (s.9)
- `retention_policy` config: category, period, trigger (account closure, last activity, transaction date), action (delete or anonymise).
- Scheduled job applies it, logs counts (no personal data), and is tested. Include logs, backups, analytics, support tickets, uploaded files.
- Prefer anonymisation that is irreversible (s.56) over pseudonymisation when you need statistics.

## 6. Security measures (s.10)
- TLS everywhere, HSTS; remove `verify=False`/`rejectUnauthorized:false` and fix the chain instead.
- Passwords: argon2id (or bcrypt/scrypt/PBKDF2 with proper cost); never reversible encryption or fast hashes. With only the standard library, `hashlib.pbkdf2_hmac("sha256", pw, os.urandom(16), 600_000)` is a sound default (`hashlib.scrypt` is missing from some Python builds, so check before choosing it). Store `scheme$iterations$salt$hash` so the cost can rise later.
- Migrating old hashes (for example MD5): dual-read. Verify against the legacy hash with a constant-time compare (`hmac.compare_digest`) and, on a successful login, re-hash with the new scheme and save it. Users who never log in keep the legacy hash until a reset or forced-reset campaign, which is a product decision. Check that the stored column is wide enough (about 120 characters) and what other systems receive the hash.
- Secrets: environment or secret manager; rotate any that were committed.
- Encryption at rest: managed disk/DB encryption plus field-level encryption for identifiers and special categories (envelope keys in a KMS).
- Access control: authentication on all personal-data routes, role-based authorization, least privilege, separate admin tooling with audit trail.
- Audit logging of reads/changes of personal data (actor, action, subject id, timestamp), protected from tampering.
- Log redaction: central filter that masks email/phone/NIC/tokens; ban personal data in URLs and error messages.
- Non-production uses synthetic or masked data.

## 7. Trackers and cookies (Sch. III, s.5)
- Consent-mode loader: analytics/ads tags are injected only after the user opts in; default off; strictly necessary cookies are exempt from consent but still disclosed.
- Preferences centre with withdraw option; log consent (pattern 1).
- Server-side: do not forward identifiers to third-party analytics without consent.

## 8. Marketing messages (s.27)
- Send only to users with a granted `marketing` consent (pattern 1).
- Every email/SMS: sender identity, nature of the message, free opt-out (unsubscribe link, `List-Unsubscribe` header, "reply STOP" for SMS); honour opt-outs immediately.
- Collect opt-out instructions at the time contact details are collected.
- Keep a suppression list that survives re-imports.

## 9. Cross-border transfers and processors (ss.21, 22, 26)
- Inventory in `docs/pdpa/` (use the `cross-border-assessment` template): vendor, purpose, data categories, location, instrument or s.26(3) exception, contract status.
- Make hosting region and vendor endpoints configuration, not hard-coded, so a region change does not need a code change.
- Data minimisation before export (strip identifiers sent to analytics, error trackers, LLM APIs).
- Contract checklist for processors (ss.21(1)(b), 22): use `processor-agreement-checklist` template.
- Authority-specified instruments (s.26(2)) are pending: record the chosen safeguard and revisit when the Authority publishes directives.

## 10. Breach readiness (s.23)
- Detect: alerts on abnormal access/exports, failed-auth spikes, secrets exposure.
- Runbook and contact tree from the `breach-response` template; register of incidents with facts, effects, actions.
- The Authority's timing/form rules are pending; set a conservative internal target (the template proposes 72 hours as an internal default, clearly labelled as not a statutory figure).

## 11. Profiling and DPIA (s.24)
- If the product evaluates people systematically and extensively (scoring, behavioural profiling), or monitors public areas or networks, run the `dpia` template before launch and again on material change.
- Record the mitigations implemented in code (minimisation, access limits, human review).
