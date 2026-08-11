# Phishing Detection & Response Test Kit

A **benign** test kit for validating a phishing detection-and-response pipeline:

```
Microsoft Defender alert  →  Rapid7 SIEM/SOAR  →  revoke user sessions in Entra
```

Everything here is safe by design — the "EICAR philosophy" applied to phishing.
Nothing captures credentials, nothing exfiltrates, no real organization is
impersonated, and the deterministic triggers are industry-standard benign test
resources.

---

## Two goals, two sets of tools

These are **different** goals and it matters which you're testing:

| Goal | Use | Why |
|------|-----|-----|
| **Deterministically fire a Defender alert** (to exercise the Rapid7 → Entra playbook) | `test-artifacts/` | SmartScreen phishing verdicts come from URL/domain **reputation**, not HTML quality. A fresh self-hosted page usually renders fine no matter how convincing. You need resources the detection clouds already know. |
| **Test the human side** (does a user submit / report?) | `index.html`, `gophish/` | A realistic but inert lure exercises content heuristics and user-reporting behavior. |

Start with the deterministic triggers to prove the automated pipeline; add the
realistic lure for awareness testing.

---

## What's in here

| Path | What it is |
|------|-----------|
| `index.html` | Inert simulated two-step sign-in (fictional **Contoso**). Captures **nothing** — the submit handler `preventDefault()`s, makes zero network calls, sets no cookie/storage. Visible "AUTHORIZED SECURITY TEST" banner + watermark. |
| `serve.py` | Minimal local server for `index.html`. Adds `/healthz` and an `X-Test-Surface` header so the surface is positively identifiable. Binds loopback by default. |
| `test-artifacts/eicar.com.txt` | Byte-exact 68-byte EICAR string. Guaranteed Defender **AV** detection on download/scan. |
| `test-artifacts/triggers.html` | Launcher linking the standardized **phishing** triggers: AMTSO test page, Microsoft's first-party SmartScreen/Defender demo sites, and Attack Simulation Training. |
| `deploy/HOSTING.md` | Azure + AWS hosting recipes, with guardrails and teardown. |
| `gophish/` | Assets for an authorized GoPhish awareness campaign. `capture_passwords=False` by design. |

---

## Safety controls

- **No credential capture.** `index.html` keeps nothing; GoPhish assets set
  `capture_passwords=False`.
- **No real-org impersonation.** Fictional "Contoso" brand throughout.
- **Self-identifying.** Visible banner + watermark on the page; `X-Test-Surface`
  header and `/healthz` from the server; `noindex` on every page.
- **Benign triggers only.** EICAR, AMTSO, and Microsoft first-party demo pages —
  all industry-agreed test resources with no malicious payload.

---

## Mapping to your SOAR workflow

1. **Trigger** — detonate a deterministic trigger from `test-artifacts/`
   (AMTSO / SmartScreen demo for phishing, EICAR for AV), or run Attack
   Simulation Training.
2. **Detect** — confirm the alert appears in Microsoft Defender.
3. **Ingest** — confirm the alert flows into Rapid7 (SIEM) and matches your
   detection rule / SOAR trigger.
4. **Respond** — have the SOAR playbook call Entra `revokeSignInSessions`.
   **Point it at a dedicated test identity first.** Revocation is reversible —
   the user simply re-authenticates — so a test account is the safe blast radius
   while you prove the playbook.
5. **Awareness (optional)** — add the `index.html` lure / GoPhish campaign for
   the human-reporting side once the automated path is validated.

---

## Quick start

```bash
# Serve the inert lure locally
python3 serve.py                 # http://127.0.0.1:8080  (+ /healthz)

# Verify the EICAR file is intact (canonical SHA256)
sha256sum test-artifacts/eicar.com.txt
# 275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f

# Open the deterministic trigger launcher
#   test-artifacts/triggers.html
```

---

## Scope & authorization

Use only against systems, tenants, and people you are authorized to test. This
kit is for internal detection/response validation and consented awareness
training. It deliberately contains nothing that could function as a real
phishing kit.
