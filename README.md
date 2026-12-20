# CodeAlpha_SecureCodingReview

Secure coding audit of a sample Python Flask application (`vulnerable_app.py`) and its remediated version (`secure_app.py`), combining static analysis (**Bandit**) with manual review.

## Findings & Remediation

| ID | Vulnerability | Severity | Location | Remediation |
| :--- | :--- | :--- | :--- | :--- |
| V-01 | Hardcoded Secret Key | Medium/High | `vulnerable_app.py` | Read secret from environment variable (`APP_SECRET_KEY`) |
| V-02 | Weak Password Hashing (MD5) | Medium/High | `vulnerable_app.py` | Replaced with salted hashing via `werkzeug.security` |
| V-03 | SQL Injection | High | `vulnerable_app.py` | Replaced f-string SQL with parameterized queries (`?`) |
| V-04 | OS Command Injection | High | `vulnerable_app.py` | Validated IP address and used `subprocess.run` list args |
| V-05 | Debug Mode Enabled | Medium | `vulnerable_app.py` | Set `debug=False` |

## Static Analysis Reports
- Before fix: `bandit_report.txt`
- After fix: `bandit_clean_report.txt`

## How to Reproduce
```bash
pip install bandit flask werkzeug
bandit -r vulnerable_app.py -f txt -o bandit_report.txt
bandit -r secure_app.py -f txt -o bandit_clean_report.txt