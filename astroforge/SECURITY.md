# Security Policy

## Supported Versions

We actively support and provide security updates for the following versions:

| Version | Supported          | Status |
| ------- | ------------------ | ------ |
| 2.0.x   | :white_check_mark: | Active Development |
| < 2.0   | :x:                | No longer supported |

## Reporting a Vulnerability

**DO NOT** report security vulnerabilities through public GitHub issues.

Instead, please report security vulnerabilities to:
- **Email**: security@tejl.com (or contact the development team directly)
- **Response Time**: We aim to acknowledge within 48 hours
- **Fix Timeline**: Critical vulnerabilities will be patched within 7 days

Please include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

## Security Best Practices

### For Developers

#### 1. Input Validation

**ALL external inputs MUST be validated:**

```python
from pydantic import BaseModel, Field

class ConfigRequest(BaseModel):
    project: str = Field(..., min_length=1, max_length=100, pattern="^[a-zA-Z0-9_-]+$")
    content: str = Field(..., min_length=1, max_length=100000)
```

**User-provided strings MUST be sanitized:**
- Validate length limits
- Check for dangerous characters
- Use Pydantic models at API boundaries

**File uploads MUST have restrictions:**
- Size limits (max file size)
- Type restrictions (allowed extensions)
- Content validation

#### 2. Path Handling

**ALWAYS use `safe_path_join()` for user-provided paths:**

```python
from pathlib import Path
from src_py.security.path_utils import safe_path_join

# SECURE
base = Path("/app/config")
user_path = request.path  # From user input
safe_path = safe_path_join(base, user_path)  # Validates against traversal

# INSECURE - DON'T DO THIS
unsafe_path = base / user_path  # Can escape base directory!
```

**NEVER trust user input for file paths:**
- Always validate against allowed base directories
- Use `is_safe_path()` to verify paths
- Resolve symlinks and check final destination

#### 3. Secrets Management

**NEVER hardcode secrets in code:**

```python
# BAD
API_KEY = "sk-1234567890abcdef"

# GOOD
import os
from src_py.exceptions import ConfigurationError

API_KEY = os.getenv("OPENAI_API_KEY")
if not API_KEY:
    raise ConfigurationError("OPENAI_API_KEY environment variable not set")
```

**Environment variable checklist:**
- Always use environment variables for secrets
- Keep `.env` in `.gitignore` (verify it's there!)
- Provide `.env.example` with placeholders
- Document all required environment variables
- Never commit `.env` files to version control

#### 4. Code Injection Prevention

**Prohibited patterns:**

```python
# FORBIDDEN
eval(user_input)
exec(user_input)
compile(user_input, '<string>', 'exec')

# DANGEROUS
os.system(f"command {user_input}")  # Shell injection risk
subprocess.run(f"command {user_input}", shell=True)  # NEVER use shell=True with user input
```

**Safe patterns:**

```python
# SAFE - Using list format (no shell interpretation)
subprocess.run(["command", user_input], shell=False)

# SAFE - Parameterized commands
subprocess.run(["git", "log", "--author", user_name])  # Each arg separate
```

**YAML/JSON parsing:**

```python
# UNSAFE
import yaml
data = yaml.load(file)  # Allows arbitrary Python object execution!

# SAFE
data = yaml.safe_load(file)  # Only loads basic types
```

#### 5. Dependency Management

**Regular security audits:**

```bash
# Run before every commit
poetry run safety check

# Run weekly
poetry show --outdated
poetry update  # Update to latest secure versions
```

**Update vulnerable packages immediately:**
- Monitor security advisories
- Update dependencies regularly
- Test after updates

#### 6. Server Configuration

**Dashboard security:**

```python
# INSECURE - Binds to all interfaces
uvicorn.run(app, host="0.0.0.0", port=8000)

# SECURE - Localhost only (default)
host = os.getenv("DASHBOARD_HOST", "127.0.0.1")
uvicorn.run(app, host=host, port=8000)
```

**Use environment variables for configuration:**
- `DASHBOARD_HOST` - Bind address (default: 127.0.0.1)
- `DASHBOARD_PORT` - Port number (default: 8000)
- Set to `0.0.0.0` ONLY with firewall protection

## Secure Development Workflow

### Pre-commit Checks

Our pre-commit hooks automatically check for:
- Bandit security scan (blocks commits with high/medium severity issues)
- Ruff linting (catches common security anti-patterns)
- MyPy type checking (prevents type-related vulnerabilities)
- Large file detection (prevents accidental secret commits)
- Private key detection (blocks SSH/API keys)

### CI/CD Security Gates

GitHub Actions automatically:
- Runs Bandit security scan on every push
- Executes Safety dependency audit
- Enforces MyPy strict type checking
- Runs full test suite with security tests

**Builds will FAIL if security issues are detected.**

## Known Vulnerabilities

### Current Status

| Issue | Severity | Status | Notes |
|-------|----------|--------|-------|
| py 1.11.0 (CVE-2022-42969) | LOW | Accepted Risk | DISPUTED CVE, transitive dependency via interrogate |
| None | - | - | All other vulnerabilities resolved |

### Resolved Vulnerabilities

| CVE | Package | Fixed Version | Date Resolved |
|-----|---------|---------------|---------------|
| CVE-2025-8869 | pip | 26.0.1+ | 2026-02-09 |

## Security Testing

### Running Security Tests

```bash
# Run all security tests
poetry run pytest tests/unit/security/ -v

# Run Bandit scan
poetry run bandit -r src_py/ -ll

# Run Safety check
poetry run safety check

# Full security audit
just security-audit  # (if justfile target exists)
```

### Security Test Coverage

- Path traversal prevention: 21 tests
- Input validation: Covered by unit tests
- Code injection: Prevented by code review + Bandit
- Secrets detection: Pre-commit hooks

## Incident Response

### If a Vulnerability is Discovered

1. **Assess Severity**
   - Critical: Data breach, remote code execution
   - High: Privilege escalation, authentication bypass
   - Medium: Information disclosure, denial of service
   - Low: Minor issues with limited impact

2. **Immediate Actions**
   - Document the vulnerability
   - Determine affected versions
   - Create patch branch
   - Develop and test fix

3. **Communication**
   - Notify security team
   - Prepare security advisory
   - Plan coordinated disclosure

4. **Remediation**
   - Deploy fix to production
   - Release patched version
   - Update security advisories
   - Document in SECURITY.md

## Security Contacts

- **Primary**: TEJL Development Team
- **Email**: security@tejl.com
- **Response SLA**: 48 hours for acknowledgment

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)
- [Bandit Documentation](https://bandit.readthedocs.io/)
- [Safety Documentation](https://pyup.io/safety/)

---

**Last Updated**: 2026-02-09
**Version**: 1.0
