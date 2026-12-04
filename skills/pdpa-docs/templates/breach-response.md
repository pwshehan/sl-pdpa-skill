# Personal Data Breach Response Plan (s.23)

Owner: {{owner}} · Version {{version}} · Incident lead: {{role}} · DPO: {{dpo_contact}}

## Status of external rules
Section 23 requires notifying the Data Protection Authority in the form, manner and time set by the Authority's rules, and sets out that the rules also decide when affected data subjects must be told. [TO CONFIRM: check for published rules.] Until then this plan uses **internal defaults**, which are not statutory figures: notify the DPO immediately on suspicion, decide on Authority notification within 72 hours of becoming aware, and tell affected people without undue delay when there is a risk of harm.

## What is a personal data breach (s.56)
Any act or omission causing accidental or unlawful destruction, loss, alteration, unauthorised disclosure of, or access to, personal data.

## Phases
1. **Detect and report.** Anyone reports to {{channel}} immediately. Sources: monitoring alerts, vendor notices (processors must tell us: require this in contracts), user reports.
2. **Triage (within hours).** Open an incident record: time found, systems, data categories (special categories? children?), number affected, whether data was encrypted, ongoing or contained.
3. **Contain.** Revoke credentials, isolate systems, stop exposure, preserve logs and evidence.
4. **Assess risk of harm** to data subjects (identity theft, discrimination, financial loss, safety). Record reasoning.
5. **Notify.** Authority: per its rules or the internal default above; content: nature of breach, categories and approximate numbers, likely consequences, measures taken, DPO contact. Data subjects: plain-language notice when required by the rules or when harm risk is high; processors/controllers as contracted.
6. **Remediate and review.** Root cause, fixes, DPMP and DPIA updates (s.12, s.24), training. Self-reporting and cooperation are mitigating factors for penalties (s.39(d), (f)).
7. **Record.** Keep a breach register even for breaches not notified.

## Contacts
Executive sponsor · Legal counsel · IT/security lead · Communications · Processors' security contacts · Authority notification channel [TO CONFIRM].

## Exercise
Run a tabletop exercise every {{interval}}; log findings.
