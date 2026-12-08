import hashlib
import logging

import requests

SECRET_KEY = "s3cr3tK3yValue99"


def register(email, password, nic_number):
    pw_hash = hashlib.md5(password.encode()).hexdigest()
    logging.info("new user %s password %s", email, password)
    requests.post("http://api.partner-crm.com/users",
                  data={"email": email, "nic": nic_number, "pw": pw_hash},
                  verify=False)
    return pw_hash


def decide_loan(user):
    if user.credit_score < 600:
        return auto_reject(user)
    return "manual"


def lookup(email):
    return requests.get("https://internal.local/find?email=" + email + "&email=" + email)
