# Consent wording and UI rules (Schedule III, s.14, s.27)

## Rules the interface must follow
1. You can show consent later (store who, what purpose, when, which text version). Sch. III(a)
2. Present the request separately from terms and conditions, in clear plain language. Sch. III(b)
3. No pre-ticked boxes. Consent is a clear affirmative action; one box per purpose.
4. Do not make a service depend on consent to processing it does not need. Sch. III(c)
5. Tell people before they consent that they can withdraw at any time. Sch. III(d)
6. Withdrawal is as easy as consent (same channel, no extra hurdle). s.14(1)
7. Special categories: explicit consent for stated purposes. For a child (under 16): consent of a parent or legal guardian. Sch. II(a)
8. Marketing messages: separate consent, free opt-out at collection and in every message, sender identity and nature of the message. s.27

## Text blocks

### Generic purpose consent
> [ ] I agree that {{controller_legal_name}} may {{specific_purpose}} using my {{data_categories}}.
> You can withdraw this consent at any time at {{withdrawal_link}}. Withdrawing does not affect what we did before. See our [Privacy Notice]({{notice_link}}).

### Marketing messages (s.27)
> [ ] Send me offers and news from {{controller_legal_name}} by {{email_sms_channels}}.
> Messages will identify us as the sender. Every message includes a free way to opt out, and you can also opt out at {{preferences_link}}.

### Analytics / advertising cookies
> [ ] Allow analytics cookies from {{vendor_list}} to measure how the site is used. Data may be processed in {{countries}}.
> Off by default. You can change this at {{preferences_link}}.

### Parent / guardian consent (children under 16)
> I am the parent or legal guardian of {{child_name_or_ref}} and I consent to {{purpose}}. [verification step: {{method}}]

### Special category (explicit consent)
> [ ] I explicitly consent to {{controller_legal_name}} processing my {{special_category}} for {{specific_purpose}} only.

### Cross-border consent (only if you rely on s.26(3)(a))
> [ ] I understand my data will be sent to {{country}}, where protections may differ ({{risk_summary}}), and I consent.

## Consent record fields
subject_id · purpose · granted (true/false) · text_version · text_hash · channel · timestamp · actor (self/guardian/agent).
