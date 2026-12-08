import sendgrid


def send_campaign(recipients):
    client = sendgrid.SendGridAPIClient("SG.livekeyvalue12345")
    for r in recipients:
        client.send(to=r, subject="Big sale", body="Buy now")
