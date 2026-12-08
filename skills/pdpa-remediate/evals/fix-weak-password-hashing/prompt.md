---
tags: [sl-pdpa]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

the audit said we hash passwords with md5 in app.py, which is a PDPA security problem. fix just that one issue please. show me what you plan to change first, and keep existing users able to log in.

Input files: app.py, models.py, mailer.py, config.py, templates/signup.html
