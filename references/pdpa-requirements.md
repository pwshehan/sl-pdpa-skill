# Sri Lanka PDPA: requirements as amended

Source: Personal Data Protection Act, No. 9 of 2022 ("Act"), as amended by the Personal Data Protection (Amendment) Act, No. 22 of 2025 ("2025 Amendment"). Where they differ, the amended text applies. This is a developer-oriented summary, not legal advice. Check `sources.md` and confirm commencement and any Authority rules before relying on it.

## Commencement status (verify)
- Section 1(3) is replaced by the 2025 Amendment: all provisions except s.1 come into force on dates the Minister appoints by Gazette Order. The earlier 18-36 month windows and the Part IV/V date rules (s.1(4), (5)) are repealed.
- Treat every obligation as "in force or imminent" and ask the user to confirm the current Gazette position.
- The Data Protection Authority's first rules are due within 36 months of Part V commencement (s.52(2) as amended).

## Who and what is covered (s.2)
Applies where processing takes place wholly or partly in Sri Lanka, or the controller/processor is domiciled, resident, or incorporated in Sri Lanka, offers goods or services to people in Sri Lanka (including targeting), or monitors behaviour (including profiling) of people in Sri Lanka. Excludes purely personal or household use, and non-personal data.

Key definitions (s.56):
- **Personal data**: any information that identifies a person directly or indirectly (name, ID number, financial data, location data, online identifier, or physical/genetic/psychological/economic/cultural/social identity factors).
- **Data subject**: identified or identifiable living **or deceased** person.
- **Special categories**: racial/ethnic origin (including photographs that may indicate it), political opinions, religious/philosophical beliefs, genetic data, biometric data for unique identification (facial images, fingerprints, iris), health data, sex life/orientation, offences/criminal proceedings/convictions, and **data relating to a child (under 16)**.
- **Financial data**: account/card identifiers, financial status, credit history, remuneration.
- **Controller**: decides purposes and means. **Processor**: separate entity processing on the controller's behalf (an employee or internal department is not a processor).
- **Anonymise**: permanent removal of identifiers. **Pseudonymise**: not attributable without separately held additional information.
- **Consent**: freely given, specific, informed, unambiguous; written declaration or affirmative action.
- **Data Protection Officer (DPO)**: may be a third party (2025 Amendment).
- **Public authority**: Ministry, Department, Provincial Council, local authority (excludes public corporations and Companies Act companies after the amendment).
- **Third country**: any territory other than Sri Lanka (2025 Amendment).

## Part I: obligations of controllers
| Section | Obligation | Developer meaning |
|---|---|---|
| s.4 | Comply with all obligations | Accountability baseline |
| s.5 | Lawful processing: a Sch. I condition; plus Sch. II for special categories; Sch. III for consent; Sch. IV for criminal investigations | Record the lawful basis per data flow |
| s.6 | Specified, explicit, legitimate purposes; no incompatible further use | Purpose recorded per field/table; no silent reuse (e.g. analytics, ads) |
| s.7 | Adequate, relevant, proportionate (minimisation) | Do not collect fields you do not need |
| s.8 | Accurate and up to date; erase or rectify without undue delay | Edit/correct flows; sync to copies |
| s.9 | Identifiable form kept no longer than necessary | Retention schedule and automated purge/anonymisation |
| s.10 | Integrity and confidentiality: encryption, pseudonymisation, anonymisation, access controls; prevent unauthorised/unlawful processing, loss, destruction, damage | TLS, encryption at rest, hashing, RBAC, audit logs, backups |
| s.11 | Provide Sch. V information, and information on decisions about requests, concisely and accessibly | Privacy notice at collection points |
| s.12 | Data Protection Management Programme (DPMP): catalogued records, risk-scaled, DPIA safeguards, governance integration, internal oversight, complaint receipt, inquiry and breach identification, periodic review, facilitate rights ss.13-16, 18 | Records of processing, complaint channel, review cadence. Authority guidelines come via new s.51A (s.12(2) repealed) |

### Schedule I: conditions for lawful processing (any one)
(a) consent; (b) contract necessity or pre-contract steps at the data subject's request; (c) legal obligation; (d) emergency threatening life/health/safety; (e) public interest or statutory function; (f) legitimate interests, unless overridden by the data subject's interests (especially a child). Items (g)/(h) define public interest and legitimate interest (client/service relationship, reasonable expectation, strictly necessary fraud prevention, strictly necessary and proportionate network/information security).

### Schedule II: special categories (any one)
(a) explicit consent for specified purposes (for a child, the parent or legal guardian) unless another law prohibits; (b) employment, social security, public health obligations under written law with safeguards; (c) emergency where subject cannot consent; (d) manifestly made public by the data subject; (e) legal claims; (f) written-law purpose or public interest, necessary and proportionate with safeguards; (g) preventive/occupational medicine, diagnosis, care, by a licensed health professional; (h) archiving, research or statistics in accordance with law with safeguards.

### Schedule III: consent conditions (all)
(a) controller can demonstrate consent; (b) consent request clearly distinguishable from other matters, plain language; (c) consent not "freely given" if a contract or service is conditional on consent to unnecessary processing; (d) subject told before consenting that consent can be withdrawn at any time.

### Schedule V: information to give at collection
(a) controller identity and contact (and representative); (b) DPO contact; (c) purposes and legal basis; (d) legitimate interest pursued (if Sch. I(f)); (e) categories of data; (f) right to withdraw consent and how; (g) recipients or third parties; (h) cross-border transfers; (i) retention period or criteria; (j) data subject rights and how to exercise; (k) right to complain to the Authority; (l) whether provision is statutory/contractual/required and consequences of not providing; (m) automated decision-making including profiling, with meaningful information on logic, significance, consequences.
Further items: new-purpose processing needs the same information (item 2); indirect collection requires the source and whether publicly accessible (item 4), delivered within a reasonable time and at most one month, at first communication, or first disclosure (item 5); exemptions in item 6.

## Part II: data subject rights (written requests)
| Section | Right |
|---|---|
| s.13 | Access: confirmation of processing plus Sch. V information |
| s.14 | (1) Withdraw consent at any time (prior processing stays lawful); (2) object/refrain from processing where based on Sch. I (e)/(f) or Sch. II (f) |
| s.15 | Rectify or complete inaccurate/incomplete data without undue delay |
| s.16 | Erasure where processing breaches ss.5-11, consent withdrawn, or law/court requires |
| s.17 (amended) | Respond in writing **without undue delay and within one month**. Extension of up to a further two months (three total) for assigned reasons, notified before the first month ends. Refusals need reasons (unless law prohibits) and notice of the right to appeal to the Authority. Applies to ss.13, 14, 15, 16 **and 18**. **Free of charge** unless the Authority sets circumstances for fees by rule. Fee-details provision (old s.17(7)) repealed. Original text said 21 working days; that is superseded |
| s.17(2) | Permitted refusal grounds: national security, public order, inquiries/investigations, crime prevention, others' rights, technical/operational feasibility (subject to s.17(4)), inability to verify identity (subject to s.17(4)), legal processing requirement |
| s.17(3) | Record reasons for refusal and give them to the Authority on request |
| s.17(4) | If identity is not established, may ask for additional information |
| s.17(5) | Rights can be exercised by a parent/guardian of a minor, court-appointed guardian, a person authorised in writing, or an **heir within ten years of death** |
| s.18 | Right to review a decision based solely on automated processing with an irreversible and continuous impact on rights under the Constitution or any written law. Exceptions: authorised by law, by the Authority, consent, or contract necessity (contract exception not available for special categories) |
| s.19 (amended) | Appeal to the Authority against any refusal under ss.13, 14, 15, 16, 17(2) or 18(1). Further appeal to the Court of Appeal within 30 days (s.19(5)) |

## Part III: controllers and processors
- **s.20 DPO** (amended): mandatory for a Ministry or government department, or where core activities involve regular and systematic monitoring at a prescribed scale, special-category processing at a prescribed scale, or categories of processing the Authority designates by guideline as risk-of-harm. DPO needs prescribed qualifications; a group may share one DPO; may be an external third party. Publish DPO contact details and communicate them to the Authority. Duties: advise on obligations and how to comply, ensure compliance, staff capacity building, advise on DPIAs, cooperate with Authority directives.
- **s.21 controller duties**: use only processors giving appropriate technical/organisational measures; bind them by contract stating subject-matter, duration, nature and purpose, data types, data subject categories, controller obligations. Joint controllers are jointly responsible.
- **s.22 processor duties**: act only on written instructions; confidentiality of personnel; facilitate audits; erase/return data on written instruction at end of service. A processor that deviates or decides purposes/means is deemed a controller. Sub-processors are bound equally; processor is liable to the controller for sub-processor failures.
- **s.23 breach notification**: notify the Authority per rules (form, manner, timing). The Authority's rules set when data subjects must be notified. No fixed hours are in the Act. Use a conservative internal target (see `breach-response` template) and label it as such.
- **s.24 DPIA** (amended): required before processing involving (a) systematic and extensive evaluation of personal/special-category data including profiling, (b) systematic monitoring of publicly accessible areas or telecom networks, (c) activities the Authority determines. Involve the DPO (mandatory wording after amendment). Fresh DPIA when methodology, technology or process changes. On written request, give the Authority the DPIA and related information.
- **s.25** (amended): mitigate identified risk of harm before processing. Prior-consultation steps s.25(2)-(6) are repealed. s.25(7): consult the Authority for s.24(1) processing relating to national security, public order, public health.
- **s.26 cross-border data flow** (replaced): a controller/processor may transfer personal data outside Sri Lanka only if it ensures compliance with Parts I, II and ss.20-25, using instruments specified by Authority directive that give binding, enforceable recipient commitments. Alternatives (s.26(3)): explicit consent after being informed of risks; contract necessity; legal claims; public interest (Sch. I(g)); emergency; mere transit through Sri Lanka; other prescribed conditions. Public authorities may not transfer categories the Minister prescribes. Earlier adequacy-decision regime is removed.

## Part IV: solicited messages (s.27)
Marketing by post, telecom or electronic means only with consent meeting Sch. III. Provide free opt-out details at collection and in every message. Identify the nature of the message and the controller/third party on whose behalf it is sent. "Message" covers written, electronic, oral, pictorial, video promotion including automated calling, but excludes consented, free internet-based advertisements. Authority may set code/prefix rules. Commencement of Part IV: confirm.

## Part V and VII: authority and penalties
- Data Protection Authority powers: inspect, direct compliance, inquire on complaints, summon, fine, enter premises and seize records for imminent risk, evaluate DPMPs (ss.32-35). s.35(2)(c): compensation to aggrieved persons.
- **Penalty (s.38)**: up to LKR 10,000,000 per non-compliance with a directive, doubled for repeat non-compliance, collectible via Magistrate's Court, directors/officers personally liable unless due diligence is shown, appeal to Court of Appeal within 21 working days with cash deposit equal to the penalty, burden of proof on the controller/processor.
- s.39 aggravating/mitigating factors: gravity, duration, number affected, mitigation, **effectiveness of the DPMP (s.12)**, cooperation, data categories, self-notification of the breach, prior history.
- s.40: exemptions only by law, necessary and proportionate (national security, judiciary, crime, freedom of expression and information, etc.).
- s.51A (new): Authority may issue guidelines, including sectoral and DPMP guidelines.
