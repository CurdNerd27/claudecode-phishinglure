# GoPhish awareness-campaign assets

Assets for running an **authorized** security-awareness phishing simulation with
[GoPhish](https://getgophish.com/). This exercises the *human* side (does a user
click / report?) — it is **not** the deterministic trigger for your Defender →
Rapid7 → Entra pipeline (use `../test-artifacts/` for that).

## Files

| File | Purpose |
|------|---------|
| `email_template.html` | "Unusual sign-in" lure email. Uses GoPhish `{{.FirstName}}` / `{{.URL}}` / `{{.Tracker}}` placeholders. |
| `landing_page.html`   | Fictional Contoso sign-in. POSTs so GoPhish logs the submit event. |
| `import.py`           | Provisions template, landing page, sending profile, and a pilot group via the GoPhish Admin API. |

## Safety model (do not weaken)

- **`capture_passwords = False`** — `import.py` sets this on the landing page.
  GoPhish records the teachable *"user submitted data"* event **without storing
  the password value**. You get the awareness signal; you never hold a real
  secret.
- **Fictional brand only** — everything uses "Contoso." No real organization is
  impersonated. Do not swap in a real brand you are not authorized to represent.
- **Consented population** — run against people covered by your organization's
  authorized testing scope. Start with the single pilot recipient.
- **Redirect to training** — `--redirect-url` should point at your awareness /
  training page so submitters are educated immediately.

## Usage

```bash
pip install requests

# Preview without touching the server
python3 import.py --url https://gophish.internal:3333 \
                  --api-key <ADMIN_API_KEY> \
                  --redirect-url https://awareness.internal/training \
                  --dry-run

# Provision for real
python3 import.py --url https://gophish.internal:3333 \
                  --api-key <ADMIN_API_KEY> \
                  --redirect-url https://awareness.internal/training
```

Review everything in the GoPhish UI before launching.
