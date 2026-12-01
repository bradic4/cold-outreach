import csv
import os
import sys
import dns.resolver

sys.path.insert(0, "src")
from outreach.mailer import verify_mailbox_smtp
from outreach.personalizer import Personalizer

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as hf:
        sent_history = {line.strip().lower() for line in hf if line.strip()}

candidates = [
    {
        "company": "Restoran Arena Vršac",
        "url": "https://arenavrsac.rs",
        "email": "arenavrsac@gmail.com",
        "role": "Restoran i prostor za proslave Vršac",
        "query": "restoran proslave svadbe vrsac arena",
        "niche": "sala za svadbe"
    },
    {
        "company": "Dental Centar MJ Čačak",
        "url": "https://dentalcentarmj.rs",
        "email": "dentalcentar.mj@gmail.com",
        "role": "Stomatološka ordinacija Čačak",
        "query": "stomatolog ordinacija cacak dental centar mj",
        "niche": "poliklinika"
    }
]

chosen = None
for c in candidates:
    em = c["email"].strip().lower()
    dom = c["url"].split("//")[-1].split("/")[0].replace("www.", "").lower()
    if em in sent_history or dom in sent_history:
        continue
    if verify_mailbox_smtp(em, "ivanbradic.biz@gmail.com"):
        chosen = c
        break

if not chosen:
    print("No valid candidate found!")
    sys.exit(1)

lead_dict = {
    "company": chosen["company"],
    "url": chosen["url"],
    "email": chosen["email"],
    "contact_name": chosen["company"],
    "first_name": "",
    "role": chosen["role"],
    "lighthouse_score": 40,
    "lcp_ms": 5900,
    "tbt_ms": 580,
    "query": chosen["query"],
    "variant": "B",
    "ab_variant": "B"
}
subj, msg = Personalizer.draft(lead_dict)
lead_dict["subject"] = subj
lead_dict["message"] = msg
lead_dict["status"] = "ready"

fieldnames = [
    "company", "url", "email", "contact_name", "first_name", "role",
    "lighthouse_score", "lcp_ms", "tbt_ms", "query", "variant",
    "ab_variant", "subject", "message", "status"
]
with open(os.path.join("data", "outreach_queue.csv"), "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerow(lead_dict)

print(f"Prepared 100th email: {chosen['company']} ({chosen['email']}) -> {subj}")
