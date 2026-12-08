# findings.json schema (input to `render_report.py`)

The auditor writes this after judging scanner output, then runs:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/pdpa-audit/scripts/render_report.py" findings.json -o PDPA-AUDIT-REPORT.html
```

```json
{
  "project": "Acme Shop",
  "date": "2026-12-08",
  "scope": "api/, web/, infra/",
  "role": "controller",
  "summary": "One or two honest sentences on the overall position.",
  "findings": [
    {
      "id": "F1",
      "area": "Transparency",
      "section": "s.11, Sch. V",
      "status": "fail",
      "severity": "high",
      "title": "No privacy notice at collection points",
      "why": "Signup and the demo form collect name, email and phone with no notice or link.",
      "evidence": ["web/signup.tsx:40", "api/book-demo.ts:12"],
      "fix": ["Publish a notice covering Schedule V items", "Link it from every form"],
      "law": "Schedule V lists what must be told to data subjects (s.11).",
      "effort": "S"
    }
  ],
  "positives": [{"title": "bcrypt password hashing", "example": "api/auth.ts:29"}],
  "inventory": [
    {"data": "Email, name, phone", "where": "prisma/schema.prisma:59", "category": "contact",
     "purpose": "account", "third_parties": "Brevo (email)"}
  ],
  "cannot_verify": ["DPO appointment", "Processor contracts"],
  "amended_notes": ["DSR response window is one month and requests are free"],
  "next_steps": ["Run pdpa-docs for the privacy notice"],
  "coverage": {"files_scanned": 412, "not_read": "infra repo, vendor contracts"}
}
```

Rules
- `status`: `fail` | `partial` | `pass` | `na`. Use `pass` only with evidence you read; `na` only with the reason in `why`.
- `severity`: `high` | `medium` | `low`. Score = (pass + 0.5 x partial) / (pass + partial + fail). Any high-severity `fail` makes the verdict "Not aligned yet".
- `evidence` holds `path:line` only. Never put personal data or secrets in any field.
- Raw scanner JSON is accepted too; its hits show as "Needs review" and no score is computed.
- The renderer refuses to overwrite an existing file unless `--force`.
