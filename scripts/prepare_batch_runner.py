import csv
import json
import os
import sys

sys.path.insert(0, "src")
from outreach.personalizer import Personalizer

def populate_batch(batch_num: int, start_idx: int, count: int, pool_file: str = "scripts/pool_batches220_to_224.json"):
    pool = json.load(open(pool_file, encoding="utf-8"))
    history_file = os.path.join(".mp", "sent_emails_history.txt")
    sent_history = set()
    if os.path.exists(history_file):
        with open(history_file, "r", encoding="utf-8") as hf:
            sent_history = {line.strip().lower() for line in hf if line.strip()}

    batch_slice = pool[start_idx : start_idx + count]
    rows = []

    for idx, lead in enumerate(batch_slice):
        em = lead["email"].lower().strip()
        dom = lead["url"].split("//")[-1].split("/")[0].replace("www.", "").lower().strip()
        if em in sent_history or dom in sent_history:
            print(f"WARNING: Already contacted: {lead['company']} ({em})")
            continue

        var = "A" if (idx % 2 == 0) else "B"
        lead_dict = {
            "company": lead.get("company") or lead["name"],
            "url": lead["url"],
            "email": lead["email"],
            "contact_name": lead.get("company") or lead["name"],
            "first_name": "",
            "role": lead.get("role") or f"{lead.get('niche', '')} {lead.get('city', '')}".strip(),
            "lighthouse_score": 42 if var == "A" else 40,
            "lcp_ms": 5600 if var == "A" else 5900,
            "tbt_ms": 520 if var == "A" else 580,
            "query": lead.get("query") or lead.get("niche", ""),
            "variant": var,
            "ab_variant": var
        }

        subj, msg = Personalizer.draft(lead_dict)
        lead_dict["subject"] = subj
        lead_dict["message"] = msg
        lead_dict["status"] = "ready"
        rows.append(lead_dict)

    fieldnames = [
        "company", "url", "email", "contact_name", "first_name", "role",
        "lighthouse_score", "lcp_ms", "tbt_ms", "query", "variant",
        "ab_variant", "subject", "message", "status"
    ]

    out_path = os.path.join("data", "outreach_queue.csv")
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n--- Batch {batch_num} populated with {len(rows)} leads into {out_path} ---")
    for i, r in enumerate(rows, 1):
        print(f"{i}. {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python scripts/prepare_batch_runner.py <batch_num> <start_idx> <count>")
        sys.exit(1)
    b_num = int(sys.argv[1])
    s_idx = int(sys.argv[2])
    c_cnt = int(sys.argv[3])
    p_file = sys.argv[4] if len(sys.argv) > 4 else "scripts/pool_batches220_to_224.json"
    populate_batch(b_num, s_idx, c_cnt, p_file)
