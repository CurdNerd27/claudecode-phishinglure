#!/usr/bin/env python3
"""
Provision an AUTHORIZED GoPhish awareness campaign from the assets in this folder.

Creates: email template, landing page, sending profile, target group, campaign.

SAFETY DEFAULTS (do not weaken without a documented authorization):
  * capture_credentials = True   -> logs the teachable "user submitted" event
  * capture_passwords   = False  -> the password value is NEVER stored
  * Fictional "Contoso" brand only; no real organization is impersonated.

Requires the target GoPhish server to be one you operate and are authorized to
use, running against a consented test population.

Usage:
    python3 import.py --url https://gophish.internal:3333 \
                      --api-key <ADMIN_API_KEY> \
                      --redirect-url https://awareness.internal/training \
                      [--dry-run]

Requires:  pip install requests
"""
import argparse
import json
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    sys.exit("This script needs 'requests'. Install with: pip install requests")

HERE = Path(__file__).resolve().parent


def read(name):
    return (HERE / name).read_text(encoding="utf-8")


def post(session, base, path, payload, dry_run):
    url = f"{base.rstrip('/')}/api/{path.lstrip('/')}"
    if dry_run:
        print(f"[dry-run] POST {url}")
        print(json.dumps(payload, indent=2)[:600])
        return {"id": "<dry-run>"}
    r = session.post(url, json=payload, timeout=30)
    r.raise_for_status()
    return r.json()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", required=True, help="GoPhish admin base URL")
    ap.add_argument("--api-key", required=True, help="GoPhish admin API key")
    ap.add_argument("--redirect-url", required=True,
                    help="Where users land after submitting (your training page)")
    ap.add_argument("--from-address", default="security-alert@contoso.example")
    ap.add_argument("--smtp-host", default="localhost:25")
    ap.add_argument("--test-recipient", default="tester@contoso.example",
                    help="Single consented test recipient for the initial run")
    ap.add_argument("--insecure", action="store_true",
                    help="Skip TLS verification (lab GoPhish with self-signed cert only)")
    ap.add_argument("--dry-run", action="store_true",
                    help="Print what would be created without calling the API")
    args = ap.parse_args()

    s = requests.Session()
    s.headers.update({"Authorization": args.api_key})
    if args.insecure:
        s.verify = False
        requests.packages.urllib3.disable_warnings()  # noqa

    # 1. Email template
    tmpl = post(s, args.url, "templates/", {
        "name": "AwarenessTest - Contoso unusual sign-in",
        "subject": "Unusual sign-in to your Contoso account",
        "html": read("email_template.html"),
        "text": "Hi {{.FirstName}}, we detected an unusual sign-in. Verify: {{.URL}}",
    }, args.dry_run)
    print(f"template id: {tmpl.get('id')}")

    # 2. Landing page  --  capture_passwords is FALSE by design
    page = post(s, args.url, "pages/", {
        "name": "AwarenessTest - Contoso sign-in",
        "html": read("landing_page.html"),
        "capture_credentials": True,
        "capture_passwords": False,          # <-- never store real passwords
        "redirect_url": args.redirect_url,
    }, args.dry_run)
    print(f"landing page id: {page.get('id')}  (capture_passwords=False)")

    # 3. Sending profile
    smtp = post(s, args.url, "smtp/", {
        "name": "AwarenessTest - SMTP",
        "host": args.smtp_host,
        "from_address": args.from_address,
        "ignore_cert_errors": args.insecure,
    }, args.dry_run)
    print(f"sending profile id: {smtp.get('id')}")

    # 4. Target group (single consented tester first)
    group = post(s, args.url, "groups/", {
        "name": "AwarenessTest - Pilot",
        "targets": [{
            "email": args.test_recipient,
            "first_name": "Test",
            "last_name": "User",
            "position": "Pilot",
        }],
    }, args.dry_run)
    print(f"group id: {group.get('id')}")

    print("\nTemplate, landing page, sending profile, and pilot group are staged.")
    print("Review them in the GoPhish UI, then launch the campaign against your")
    print("consented population. Start with the single pilot recipient.")


if __name__ == "__main__":
    main()
