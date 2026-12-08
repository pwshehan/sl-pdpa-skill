# PDPA audit checklist

Method: **auto** = scanner rule exists (see `rules.json`); **code** = Claude reviews code/config; **doc** = needs a document or human confirmation (cannot be proven from code). Severity: H high, M medium, L low.

| ID | Section | Check | Method | Sev |
|---|---|---|---|---|
| PDPA-APP-01 | s.2 | Applicability triage recorded (SL users, controller/processor, special data, public authority) | doc | - |
| PDPA-LAW-01 | s.5, Sch. I | Lawful basis documented for each processing purpose | doc | H |
| PDPA-LAW-02 | Sch. II | Special-category data has a Sch. II condition (explicit consent, etc.) | code+doc | H |
| PDPA-LAW-03 | Sch. II(a) | Under-16 users: parental/guardian consent or age gate | auto+code | H |
| PDPA-CON-01 | Sch. III(a) | Consent stored with timestamp, version, purpose (demonstrable) | auto+code | H |
| PDPA-CON-02 | Sch. III(b) | Consent request separate from T&Cs, plain language, no pre-ticked boxes | auto+code | H |
| PDPA-CON-03 | Sch. III(c) | Service not conditional on unnecessary consent | code | M |
| PDPA-CON-04 | Sch. III(d), s.14 | Withdrawal path exists and is as easy as giving consent | code | H |
| PDPA-PUR-01 | s.6 | Purposes specified per data collection; no incompatible reuse (analytics/ads) | code+doc | M |
| PDPA-MIN-01 | s.7 | Fields collected are necessary (flag sensitive fields without a stated need) | auto+code | M |
| PDPA-ACC-01 | s.8, s.15 | Users can correct data; corrections propagate | code | M |
| PDPA-RET-01 | s.9 | Retention periods defined and enforced (purge/TTL/anonymise job) | auto+code | H |
| PDPA-SEC-01 | s.10 | TLS enforced; no insecure http endpoints for personal data | auto | H |
| PDPA-SEC-02 | s.10 | Passwords hashed with bcrypt/argon2/scrypt/PBKDF2 (not MD5/SHA-1/plain) | auto | H |
| PDPA-SEC-03 | s.10 | Personal data encrypted at rest (disk/DB/field) | code+doc | H |
| PDPA-SEC-04 | s.10 | Hardcoded secrets/credentials absent | auto | H |
| PDPA-SEC-05 | s.10 | TLS certificate verification not disabled | auto | H |
| PDPA-SEC-06 | s.10 | Access control / RBAC on personal-data endpoints; least privilege | code | H |
| PDPA-SEC-07 | s.10, s.12 | Audit/access logging for personal data access | code | M |
| PDPA-SEC-08 | s.10 | No personal data in logs, URLs, error messages | auto | H |
| PDPA-SEC-09 | s.10 | Non-prod environments use synthetic/masked data | doc | M |
| PDPA-SEC-10 | s.10 | Backups encrypted and covered by retention | doc | M |
| PDPA-TRN-01 | s.11, Sch. V | Privacy notice reachable at every collection point | auto+code | H |
| PDPA-TRN-02 | Sch. V(a)-(m) | Notice contains all 13 items | doc | H |
| PDPA-RTS-01 | s.13 | Access/export endpoint or workflow | auto+code | H |
| PDPA-RTS-02 | s.15 | Rectification workflow | code | M |
| PDPA-RTS-03 | s.16 | Erasure workflow that reaches DB, caches, search indexes, backups policy, processors | auto+code | H |
| PDPA-RTS-04 | s.14(2) | Objection / stop-processing workflow | code | M |
| PDPA-RTS-05 | s.17 | Request tracking with one-month deadline, extension (max 3 months), refusal reasons, appeal notice, no fee | code | H |
| PDPA-RTS-06 | s.17(4)-(5) | Identity verification; guardian, authorised person, heir (10 years) handling | code+doc | M |
| PDPA-RTS-07 | s.18 | Solely-automated decisions (scoring, auto-rejection) have a human-review path | auto+code | M |
| PDPA-GOV-01 | s.12 | Data Protection Management Programme: records of processing, oversight, complaints, review | doc | H |
| PDPA-GOV-02 | s.20 | DPO appointed if required; contact published; Authority informed | doc | H |
| PDPA-GOV-03 | s.24 | DPIA done for systematic/extensive profiling, public-area/telecom monitoring | doc | H |
| PDPA-GOV-04 | s.21-22 | Processor contracts include s.21(1)(b) content and s.22 duties | doc | H |
| PDPA-GOV-05 | s.23 | Breach detection, response plan, Authority notification procedure | code+doc | H |
| PDPA-XBD-01 | s.26 | Inventory of outbound transfers (SaaS SDKs, cloud regions, analytics) with an instrument or exception per flow | auto+doc | H |
| PDPA-XBD-02 | Sch. V(h) | Notice discloses cross-border transfers | doc | M |
| PDPA-MKT-01 | s.27 | Marketing messages sent only to consenting users | auto+code | H |
| PDPA-MKT-02 | s.27(3)-(4) | Free opt-out in every message; sender identity and nature stated | auto+code | H |
| PDPA-TRK-01 | s.5, Sch. III | Third-party trackers/pixels load only after consent | auto+code | H |
| PDPA-IDS-01 | s.34 | Identity-management or e-verification service: confirm whether an Authority licence is required and held (categories set by advisory committee and regulations) | doc | M |
| PDPA-INV-01 | s.5(d), Sch. IV | Data from criminal investigations or related security measures is processed only as the governing written law allows, with safeguards | doc | H |
| PDPA-EXM-01 | s.40 | No exemption or restriction is assumed unless a specific law sets it out and it is necessary and proportionate | doc | M |
| PDPA-REG-01 | ss.32-35 | Records, procedures and a named contact ready for Authority directives, inquiries and complaints | doc | M |

Scoring guidance for the report: group by area (Lawfulness and consent, Security, Transparency, Rights, Governance, Cross-border, Marketing). Count High/Medium/Low findings, list "cannot verify from code" items separately, and never output a single "compliant" verdict.
