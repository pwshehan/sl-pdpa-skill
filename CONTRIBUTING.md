# Contributing

Contributions that improve accuracy are welcome.

- **Legal accuracy first.** Cite the section (and the amending section of Act No. 22 of 2025 where relevant). When the Authority publishes rules, directives or guidelines, or a Gazette Order sets commencement, update `references/` and the templates and note the source in `references/sources.md`.
- **New scanner rule:** add to `skills/pdpa-audit/scripts/rules.json` with `id`, `checklist` ID, `section`, `severity`, `confidence`, `pattern`, `advice`. Add a seeded case to `examples/vulnerable-app` and make sure `examples/clean-app` stays free of non-low findings. Prefer precise patterns over noisy ones.
- **Tests:** `python3 -m unittest tests/test_scan.py` must pass. Python 3.8+, standard library only.
- **Skills:** keep `SKILL.md` files short; put detail in `references/`. Never have a skill claim a project is "compliant".
- **Privacy:** do not commit real personal data, secrets, or client code in examples.
- **Report renderer:** `render_report.py` must stay standard-library only, escape every field, and never overwrite without `--force`. Update `references/findings-schema.md` if the shape changes.
