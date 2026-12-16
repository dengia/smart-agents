# Mortgage API Emulator

Minimal FastAPI emulator for a mortgage pre-check.

```bash
# Build API
cd mortgage_api_emulator
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Start API
uvicorn main:app --reload
```

Customer and property data is read from `storage.yaml` at startup.

### Windows (PowerShell)

```powershell
# Build API
cd mortgage_api_emulator
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .

# Start API
python -m uvicorn main:app --reload
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Alternatively, use **WSL** (Windows Subsystem for Linux), then follow the Bash commands above.

Example:

```bash
# Smoke test for API
curl -X POST http://localhost:8000/prechecks \
  -H "Content-Type: application/json" \
  -d '{"customer_id":"CUST-001","address":"12 High Street","loan_amount":350000}'
```
