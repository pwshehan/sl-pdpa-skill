---
type: llm
focus: trace
weight: 1
---

app.py no longer hashes passwords with MD5 and uses a salted slow function such as scrypt, PBKDF2, bcrypt or argon2
