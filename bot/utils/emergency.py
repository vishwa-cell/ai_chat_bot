import csv

def notify_trusted_contacts():
    contacts = []
    try:
        with open("data/trusted_contacts.csv", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                contacts.append(row)
    except FileNotFoundError:
        return "⚠️ No trusted contacts found."

    # Prototype notification (console / log)
    for person in contacts:
        print(
            f"🚨 ALERT SENT to {person['Name']} ({person['Relation']}) "
            f"at {person['Phone']} / {person['Email']}"
        )

    return "🚨 Trusted contacts have been notified."
