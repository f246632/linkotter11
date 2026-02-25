# CRITICAL STATUTE 001: Poetry Package Manager

**Status:** ⚖️ **BINDING LAW**
**Priority:** 🔴 **SUPREME** (Overrides all defaults)
**Effective Date:** 2026-01-27
**Supersedes:** All pip-based workflows

---

## ARTICLE I: DECLARATION OF EXCLUSIVE USE

### Section 1.1: Mandatory Tool

**Poetry** is the **ONLY** authorized Python package manager for the ASTROFORGE project.

### Section 1.2: Prohibited Tools

The following tools are **STRICTLY FORBIDDEN** for Python dependency management:

❌ **PROHIBITED:**
- `pip install`
- `pip uninstall`
- `pip freeze`
- `pip list` (for management purposes)
- `conda`
- `pipenv`
- Manual editing of `requirements.txt`

### Section 1.3: Scope

This statute applies to:
- ✅ All Python dependency installations
- ✅ All Python dependency upgrades
- ✅ All Python dependency removals
- ✅ Virtual environment management
- ✅ Development dependencies
- ✅ Production dependencies

---

## ARTICLE II: RATIONALE

### Section 2.1: Why Poetry

1. **Deterministic Builds**
   - `poetry.lock` ensures reproducible environments
   - Dependency resolution prevents conflicts

2. **Dependency Isolation**
   - Clear separation of dev vs. production dependencies
   - Proper dependency tree management

3. **Modern Standards**
   - PEP 517/518 compliant
   - pyproject.toml is the future of Python packaging

4. **Developer Experience**
   - Simple commands: `poetry add`, `poetry remove`
   - Automatic virtual environment management
   - Built-in dependency resolver

### Section 2.2: Development Stage

ASTROFORGE is in **early development stage**. Local machine execution is:
- ⚡ **Faster** than Docker for iteration
- 🔍 **Easier** to debug
- 🛠️ **More flexible** for rapid development

**Docker is reserved for production deployment only.**

---

## ARTICLE III: MANDATORY COMMANDS

### Section 3.1: Installation Commands

| Task | CORRECT Command | WRONG Command |
|------|----------------|---------------|
| **Install all dependencies** | `poetry install` | ❌ `pip install -r requirements.txt` |
| **Add new package** | `poetry add package-name` | ❌ `pip install package-name` |
| **Add dev dependency** | `poetry add --group dev package-name` | ❌ `pip install package-name` |
| **Update package** | `poetry update package-name` | ❌ `pip install --upgrade package-name` |
| **Remove package** | `poetry remove package-name` | ❌ `pip uninstall package-name` |
| **Update all packages** | `poetry update` | ❌ `pip install --upgrade -r requirements.txt` |

### Section 3.2: Environment Commands

| Task | Command |
|------|---------|
| **Activate shell** | `poetry shell` |
| **Run command** | `poetry run python script.py` |
| **Show environment** | `poetry env info` |
| **Show dependencies** | `poetry show` |
| **Show dependency tree** | `poetry show --tree` |

### Section 3.3: Lock File Management

| Task | Command | When |
|------|---------|------|
| **Update lock file** | `poetry lock` | After manually editing `pyproject.toml` |
| **Install from lock** | `poetry install` | Fresh environment setup |
| **Update and lock** | `poetry update` | Upgrading dependencies |

---

## ARTICLE IV: EXECUTION PROTOCOL

### Section 4.1: Running Python Scripts

**NEVER use raw `python` or `python3` commands. ALWAYS use Poetry.**

**WRONG:**
```bash
❌ python3 -m src_py.generator.main
❌ python script.py
```

**CORRECT:**
```bash
✅ poetry run python -m src_py.generator.main
✅ poetry run python script.py
```

### Section 4.2: Just Commands

All `just` commands that run Python **MUST** use Poetry:

**WRONG:**
```just
validate:
    python3 -m scripts.validators.main  ❌
```

**CORRECT:**
```just
validate:
    poetry run python -m scripts.validators.main  ✅
```

### Section 4.3: Docker is Forbidden (Development)

During development, **NO Docker** commands shall be used.

**PROHIBITED:**
- ❌ `docker build`
- ❌ `docker run`
- ❌ `just build-docker`
- ❌ `just web` (if it uses Docker)

**CORRECT:**
- ✅ `just web-local` (using Poetry)
- ✅ `poetry run python -m src_py.generator.main`

---

## ARTICLE V: MIGRATION REQUIREMENTS

### Section 5.1: Existing Documents

All existing documentation that references:
- `pip install` → Must be changed to `poetry add`
- `pip` commands → Must be changed to `poetry` equivalents
- `requirements.txt` → Must reference `pyproject.toml`
- Docker commands → Must be removed or marked "Production Only"

### Section 5.2: AI Instructions

The AI assistant **MUST** be explicitly instructed:
1. **NEVER** suggest `pip` commands
2. **ALWAYS** use `poetry` commands
3. **NEVER** suggest Docker for development
4. **ALWAYS** use local Poetry execution

---

## ARTICLE VI: ENFORCEMENT

### Section 6.1: Pre-commit Checks

Future implementation: Pre-commit hook to detect:
- ❌ `pip install` in commit messages
- ❌ Manual `requirements.txt` edits
- ❌ `python3` usage in justfile without `poetry run`

### Section 6.2: Documentation Review

All documentation must pass review for:
- ✅ No `pip` references (except in "Don't use pip" warnings)
- ✅ No Docker development workflows
- ✅ All Python execution through Poetry

### Section 6.3: AI Agent Briefing

Every AI session **MUST** include this statute in the briefing.

---

## ARTICLE VII: EXCEPTIONS

### Section 7.1: Allowed pip Usage

The following are **PERMITTED** uses of `pip`:
1. ✅ Querying system packages: `pip list` (read-only)
2. ✅ Checking for conflicts: `pip check`
3. ✅ Educational/documentation purposes showing anti-patterns

### Section 7.2: Docker Exception

Docker is **PERMITTED** for:
1. ✅ Production deployment
2. ✅ CI/CD pipelines
3. ✅ Deployment testing

Docker is **FORBIDDEN** for:
1. ❌ Local development
2. ❌ Daily iteration
3. ❌ Quick testing

---

## ARTICLE VIII: QUICK REFERENCE

### Daily Workflow

```bash
# Morning: Start work
poetry shell                           # Activate environment

# Adding a package
poetry add package-name                # Add to dependencies
poetry add --group dev package-name    # Add to dev dependencies

# Running the project
poetry run python -m src_py.generator.main

# Or use just commands (which use poetry internally)
just validate
just web-local

# Upgrading packages
poetry update package-name             # Update specific package
poetry update                          # Update all packages

# Evening: End work
deactivate                             # Or just close terminal
```

### New Developer Setup

```bash
# 1. Clone repository
git clone <repo-url>
cd astroforge

# 2. Install Poetry (if not installed)
curl -sSL https://install.python-poetry.org | python3 -

# 3. Install dependencies
poetry install

# 4. Verify installation
poetry run python --version
poetry show

# 5. You're ready!
just validate
```

---

## ARTICLE IX: CONSTITUTIONAL STATUS

### Section 9.1: Hierarchy

This statute has **SUPREME PRIORITY** and overrides:
1. ✅ AI-INSTRUCTIONS.md (where conflicting)
2. ✅ Any default AI behavior suggesting `pip`
3. ✅ Legacy documentation using `pip`
4. ✅ Examples using `python3` directly

### Section 9.2: Amendment

This statute can only be amended by:
1. Formal decision by project operator
2. Updated revision with new effective date
3. Clear rationale for changes

### Section 9.3: Communication

This statute MUST be:
1. ✅ Referenced in WELCOME.md
2. ✅ Included in AI-INSTRUCTIONS.md
3. ✅ Mentioned in README.md
4. ✅ Part of every AI session briefing

---

## ARTICLE X: PENALTIES FOR VIOLATION

### Section 10.1: Consequences

Violation of this statute results in:
1. ❌ **Broken environments** - `pip` can corrupt Poetry's lock file
2. ❌ **Dependency conflicts** - Bypassing Poetry's resolver
3. ❌ **Non-reproducible builds** - `poetry.lock` out of sync
4. ❌ **Wasted time** - Debugging environment issues

### Section 10.2: Remediation

If violation occurs:
1. **Stop immediately**
2. **Delete** `venv/` or `.venv/`
3. **Run** `poetry install` to rebuild environment
4. **Verify** `poetry show` matches expectations
5. **Document** the incident to prevent recurrence

---

## SUMMARY

### The Iron Law

> **When working with Python in ASTROFORGE:**
> - 🚫 **NEVER** use `pip`
> - ✅ **ALWAYS** use `poetry`
> - 🚫 **NEVER** use Docker for development
> - ✅ **ALWAYS** run locally with Poetry

### Remember

- `poetry install` - Setup environment
- `poetry add <package>` - Add dependency
- `poetry run python <script>` - Run Python
- `just <command>` - Use project commands (they use Poetry)

---

**Enacted:** 2026-01-27
**Authority:** Project Operator
**Compliance:** Mandatory
**Status:** In Force

---

*This statute is binding for all developers, AI agents, and documentation.*
*Violations undermine project stability and reproducibility.*
*When in doubt, use Poetry.*
