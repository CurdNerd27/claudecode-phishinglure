# Hosting the test surface

Recipes for hosting the **inert** simulation page (`../index.html`) for detection
and awareness testing. Since you run Defender/Entra, Azure options come first.

> **Reality check.** Hosting the convincing page does **not** reliably produce a
> Defender/SmartScreen *phishing* verdict — those come from URL/domain reputation
> and cloud heuristics, not HTML quality. A fresh domain usually renders fine.
> To deterministically fire a Defender alert (to test the Rapid7 → Entra
> playbook), use `../test-artifacts/` (AMTSO / SmartScreen demo / EICAR) or
> Attack Simulation Training. Host the page for the *human-facing* test only.

---

## Azure

### Option A — Static Web Apps (recommended)
Free managed TLS, and you can gate viewing behind Entra ID so only authorized
testers reach it.

```bash
az staticwebapp create \
  --name phish-sim-test \
  --resource-group rg-sec-testing \
  --source https://github.com/<you>/<repo> \
  --branch main \
  --app-location "/" \
  --login-with-github
```
Add an Entra auth requirement in `staticwebapp.config.json` to restrict access.

### Option B — Blob static website (cheapest)
```bash
az storage account create -n phishsimtest -g rg-sec-testing -l eastus --sku Standard_LRS
az storage blob service-properties update --account-name phishsimtest \
  --static-website --index-document index.html
az storage blob upload-batch -s . -d '$web' --account-name phishsimtest
```

### Option C — App Service (keeps serve.py behavior)
Use this if you want `/healthz` and the `X-Test-Surface` header live.
```bash
az webapp up --name phish-sim-test --resource-group rg-sec-testing \
  --runtime "PYTHON:3.12" --sku B1
# startup command:
az webapp config set -g rg-sec-testing -n phish-sim-test \
  --startup-file "python serve.py --bind 0.0.0.0 --port 8000"
```

---

## AWS

### Option A — S3 + CloudFront with OAC (recommended)
```bash
aws s3 mb s3://phish-sim-test
aws s3 sync . s3://phish-sim-test --exclude ".git/*"
# Front with CloudFront (managed TLS) + Origin Access Control; keep the bucket private.
```

### Option B — Amplify Hosting
Drag-and-drop or connect the repo in the Amplify console for managed TLS + CI.

### Option C — EC2 (runs the Python server)
```bash
# on the instance, inside an isolated security group:
python3 serve.py --bind 0.0.0.0 --port 8080
```

---

## Guardrails (apply to any option)

- **Isolate** — dedicated resource group / AWS account for security testing only.
- **Restrict access** — Entra login gate or IP allow-list so only testers reach it.
- **Throwaway domain** — never a look-alike of a real brand you don't own.
- **`noindex`** — the pages already send `robots: noindex`; keep it.
- **Don't host EICAR publicly** — hosts/CDNs/WAFs will quarantine it (expected).
  Detonate `eicar.com.txt` from a controlled endpoint against your own scanner
  instead.
- **Tear down** — delete the resources when the test window closes.
