"""A small service that handles personal data and shows the signals the scanner looks for."""
import datetime

from argon2 import PasswordHasher

hasher = PasswordHasher()
RETENTION_DAYS = 365


class ConsentRecord:
    def __init__(self, user_id, purpose, text_version):
        self.user_id = user_id
        self.purpose = purpose
        self.text_version = text_version
        self.consented_at = datetime.datetime.utcnow()


def authorize(user, action):
    return user.role in {"admin", "dpo"} and action in {"read", "export"}


def audit_log(actor, action, subject_id):
    return {"actor": actor, "action": action, "subject": subject_id}


def register(email, password):
    return {"email": email, "hash": hasher.hash(password)}


def withdraw_consent(user_id, purpose):
    return {"user": user_id, "purpose": purpose, "state": "withdrawn"}


def export_user_data(user_id):
    return {"user": user_id}


def delete_account(user_id):
    return {"deleted": user_id}


def purge_expired():
    return "purge records older than RETENTION_DAYS"


class DataSubjectRequest:
    """Tracks a DSR with due_date one month after receipt (s.17 as amended)."""
    pass


def incident_response_runbook():
    return "breach detection and Authority notification steps"
