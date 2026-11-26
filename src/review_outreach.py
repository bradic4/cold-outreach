import argparse
import csv
import json
import os
import sys
import time
from datetime import date

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

sys.path.insert(0, os.path.dirname(__file__))
from config import ROOT_DIR, get_email_credentials, get_outreach_sender_config
try:
    import dns.resolver
    dns.resolver.Resolver.read_hosts_file = lambda *a, **kw: None
except Exception:
    pass

from classes.Outreach import Outreach
from outreach import mailer
from outreach.personalizer import Personalizer


def load_queue(path):
    if not os.path.exists(path): raise SystemExit(f"Queue not found: {path}")
    with open(path,encoding="utf-8",newline="") as f: return list(csv.DictReader(f))


def save_queue(path, rows):
    if not rows: return
    fieldnames = []
    for r in rows:
        for k in r.keys():
            if k not in fieldnames:
                fieldnames.append(k)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--queue", default=os.path.join(ROOT_DIR, "data", "outreach_queue.csv"))
    p.add_argument("--yes", action="store_true", help="Automatically approve ready leads in queue")
    p.add_argument("--delay", type=float, default=25.0, help="Delay in seconds between sent emails")
    args = p.parse_args()
    rows = load_queue(args.queue)
    creds = get_email_credentials()
    sender = Outreach()
    sender_cfg = get_outreach_sender_config()

    missing = Personalizer.sender_missing(sender_cfg)
    if missing:
        raise SystemExit(f"Refusing to send: set outreach_sender.{', '.join(missing)} in config.json first.")
    from_addr = creds["username"]
    auth = None
    if not mailer.is_freemail(from_addr):
        auth = mailer.check_domain_auth(mailer.sender_domain(from_addr), sender_cfg.get("dkim_selector", ""))
    problems = mailer.send_gate_problems(sender_cfg, from_addr, auth)
    if problems:
        raise SystemExit("Refusing to send:\n- " + "\n- ".join(problems))

    daily_file = os.path.join(ROOT_DIR, ".mp", "outreach_sender_daily.json")
    today = date.today().isoformat()
    sent_today = 0
    stats = {}
    if os.path.exists(daily_file):
        try:
            with open(daily_file, "r", encoding="utf-8") as df:
                stats = json.load(df)
        except Exception:
            stats = {}
    if stats.get("date") != today:
        stats = {"date": today, "senders": {}}
    elif "senders" not in stats:
        # Migrate flat format to sender map
        stats["senders"] = {}
        if stats.get("count"):
            stats["senders"]["legacy"] = stats["count"]
    sent_today = stats.get("senders", {}).get(from_addr, 0)

    history_file = os.path.join(ROOT_DIR, ".mp", "sent_emails_history.txt")
    sent_history = set()
    if os.path.exists(history_file):
        with open(history_file, "r", encoding="utf-8") as hf:
            sent_history = {line.strip().lower() for line in hf if line.strip()}

    for row in rows:
        if row.get("status") not in ("ready", ""):
            continue
        email = row.get("email", "").strip().lower()
        domain = row.get("url", "").split("//")[-1].split("/")[0].replace("www.", "").strip().lower()
        if email in sent_history or domain in sent_history:
            print(f"\nSkipping already contacted lead: {row.get('company')} ({email})")
            row["status"] = "already_sent"
            save_queue(args.queue, rows)
            continue

        print("\n" + "=" * 70)
        print(f'{row.get("company")} | {row.get("url")}')
        contact_info = f"{row.get('contact_name')} <{row.get('email')}>" if row.get("contact_name") else row.get("email")
        print(f'Contact: {contact_info} ({row.get("role") or "unknown role"})')
        print(f'Perf {row.get("lighthouse_score")} | LCP {row.get("lcp_ms")}ms | TBT {row.get("tbt_ms")}ms')
        print(f'\nSubject: {row.get("subject")}\n\n{row.get("message")}\n')
        if args.yes:
            action = "s"
        else:
            try:
                action = input("[S] Send  [K] Skip  [E] Edit  [B] Blacklist  [Q] Quit: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                break
        if action == "q":
            break
        if action == "k":
            row["status"] = "skipped"
            save_queue(args.queue, rows)
            continue
        if action == "b":
            row["status"] = "blacklisted"
            save_queue(args.queue, rows)
            continue
        if action == "e":
            try:
                row["subject"] = input("Subject: ").strip() or row["subject"]
                print("Enter one-line message (blank keeps current):")
                msg = input().strip()
                if msg:
                    row["message"] = msg
            except (EOFError, KeyboardInterrupt):
                break
            save_queue(args.queue, rows)
            continue
        if action != "s":
            continue
        email = row.get("email", "").strip()
        if not email or not sender.is_valid_mx(email):
            print("Invalid/missing MX; not sent.")
            row["status"] = "invalid_email"
            save_queue(args.queue, rows)
            continue
        if not mailer.verify_mailbox_smtp(email, sender_addr=from_addr):
            print(f"Mailbox {email} rejected by server (550 User unknown); not sent.")
            row["status"] = "mailbox_rejected"
            save_queue(args.queue, rows)
            continue
        if not args.yes:
            try:
                confirm = input(f"Type SEND to confirm delivery to {email}: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if confirm != "SEND":
                continue
        if sent_today >= sender_cfg["daily_cap"]:
            print(f"Daily warm-up cap reached ({sender_cfg['daily_cap']}); stopping for today.")
            break
        try:
            msg = mailer.build_message(sender_cfg, from_addr, email, row["subject"], row["message"])
            try:
                mailer.send_message(creds, msg)
            except Exception as first_err:
                err_str = str(first_err).lower()
                if any(x in err_str for x in ["421", "busy", "timed out", "timeout", "unexpectedly closed"]):
                    print(f"Transient SMTP error ({first_err}), pausing 10 seconds before retry...")
                    time.sleep(10)
                    mailer.send_message(creds, msg)
                else:
                    raise first_err
            row["status"] = "sent"
            print("Sent.")
            if args.delay > 0:
                print(f"Waiting {args.delay}s before next email...")
                time.sleep(args.delay)
            sent_today += 1
            if "senders" not in stats:
                stats["senders"] = {}
            stats["senders"][from_addr] = sent_today
            stats["count"] = sum(stats["senders"].values())
            stats["date"] = today
            os.makedirs(os.path.dirname(daily_file), exist_ok=True)
            with open(daily_file, "w", encoding="utf-8") as df:
                json.dump(stats, df, indent=2)
            os.makedirs(os.path.dirname(history_file), exist_ok=True)
            with open(history_file, "a", encoding="utf-8") as hf:
                hf.write(email.lower().strip() + "\n")
                if domain:
                    hf.write(domain + "\n")
            sent_history.add(email.lower().strip())
            if domain:
                sent_history.add(domain)
        except Exception as exc:
            row["status"] = "send_error"
            row["send_error"] = str(exc)
            print(f"Send failed: {exc}")
        save_queue(args.queue, rows)


if __name__=="__main__": main()
