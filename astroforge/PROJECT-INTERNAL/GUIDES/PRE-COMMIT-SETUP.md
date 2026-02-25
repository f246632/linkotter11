# Pre-commit Hooks Setup Guide

## Overview

ASTROFORGE uses pre-commit hooks to enforce code quality standards automatically before commits. This ensures all committed code meets our enterprise-grade standards.

## TL;DR - Quick Start

**To prevent commit failures, ALWAYS run this BEFORE committing:**

```bash
just precommit
```

**Why commits fail:**
- Pre-commit hooks run automatically on `git commit`
- They check ALL source files (not just your changes)
- Pre-existing issues in other files can block YOUR commit
- Hooks check: ruff (style), mypy (types), bandit (security), yaml/json syntax

**Prevention workflow:**
```bash
# 1. Make changes
vim src_py/my_file.py

# 2. Run hooks BEFORE commit
just precommit

# 3. Fix any issues, repeat step 2

# 4. Commit (guaranteed to pass)
git add -A && git commit -m "message"
```

**If you forget and commit fails:**
- Read terminal output for errors
- Fix issues in YOUR files
- Run `just precommit` to verify
- Commit again

**For pre-existing issues in OTHER files:**
- Fix YOUR issues first
- Document in commit message
- Use `git commit --no-verify` sparingly

---

## Installation

### First-time Setup

1. **Install pre-commit hooks:**
   ```bash
   poetry run pre-commit install
   ```

   This creates a `.git/hooks/pre-commit` script that runs automatically.

2. **Verify installation:**
   ```bash
   poetry run pre-commit --version
   ```

### Running Hooks Manually

**Recommended: Use justfile command (simplest):**
```bash
just precommit
```
This runs all hooks and provides clear feedback.

**Check all files:**
```bash
poetry run pre-commit run --all-files
```

**Check staged files only:**
```bash
poetry run pre-commit run
```

**Check specific hook:**
```bash
poetry run pre-commit run ruff-lint
poetry run pre-commit run mypy-typecheck
```

## What Gets Checked

### 1. Ruff Linter (`ruff-lint`)
- Checks Python code for style violations
- Auto-fixes issues when possible
- Enforces PEP 8 compliance

### 2. Ruff Formatter (`ruff-format`)
- Formats Python code consistently
- Ensures uniform code style across project

### 3. MyPy Type Checker (`mypy-typecheck`)
- Validates type annotations
- Ensures type safety in `config_models` and `mcp_server` packages
- Uses strict mode configuration

### 4. Bandit Security Scanner (`bandit`)
- Scans Python code for security vulnerabilities
- Detects common security issues (CWE database)
- Checks for hardcoded secrets, unsafe functions, SQL injection risks
- Enforces security best practices

### 5. Standard Checks
- **check-yaml**: Validates YAML syntax
- **check-json**: Validates JSON syntax
- **trailing-whitespace**: Removes trailing whitespace
- **end-of-file-fixer**: Ensures files end with newline
- **check-merge-conflict**: Detects merge conflict markers
- **check-added-large-files**: Prevents large files (>500KB)
- **detect-private-key**: Detects accidentally committed private keys

## Why Commits Fail

### Common Failure Scenarios

Commits fail when ANY hook detects an issue. You won't always see clear error messages in your terminal depending on your Git client.

**The hooks check ALL source files, not just staged files** (for mypy, bandit). This means pre-existing issues in the codebase can block YOUR commit even if you didn't touch those files.

### Typical Failures

1. **Ruff Lint (UP038)**: Old-style `isinstance((str, list))` → Should be `isinstance(str | list)`
2. **MyPy (untyped decorator)**: Third-party decorators without type stubs
3. **MyPy (Field type mismatch)**: Wrong Pydantic Field default_factory usage
4. **Bandit (low severity)**: Pre-existing security warnings in other files

### When You Don't See Errors

If `git commit` silently fails:
- Check terminal scrollback (hooks print to stderr)
- Run `just precommit` manually to see full output
- Check `.git/hooks/pre-commit` exists (hooks installed?)

## How to Prevent Failures

### Recommended Workflow (Zero Failures)

**ALWAYS run hooks BEFORE attempting to commit:**

```bash
# 1. Make your changes
vim src_py/my_file.py

# 2. Run pre-commit hooks (catches issues early)
just precommit

# 3. Fix any issues found
vim src_py/my_file.py

# 4. Repeat steps 2-3 until all hooks pass

# 5. NOW commit (guaranteed to succeed)
git add -A
git commit -m "feat: my changes"
```

### Alternative: Run Quality Checks

If hooks take too long, use the faster quality command:

```bash
just quality  # Runs ruff + mypy + tests (faster, fewer checks)
```

This catches most issues but skips some hooks (yaml, json, security).

### IDE Integration (Best Experience)

Configure your editor to run checks on save:

**VS Code** (`.vscode/settings.json`):
```json
{
  "python.linting.mypyEnabled": true,
  "python.formatting.provider": "ruff",
  "editor.formatOnSave": true,
  "ruff.lint.run": "onSave"
}
```

**PyCharm**: Settings → Tools → File Watchers → Add Ruff + MyPy

With IDE integration, issues are caught WHILE you code, making hooks a safety net rather than a blocker.

## Workflow

### Recommended Commit Flow (Prevention Strategy)

**BEST PRACTICE: Check hooks BEFORE committing**

1. **Make your changes:**
   ```bash
   vim src_py/config_models/page.py
   ```

2. **Run pre-commit checks FIRST:**
   ```bash
   just precommit
   ```

   This runs the EXACT same checks that `git commit` will run, but gives you a chance to fix issues before attempting the commit.

3. **Fix any issues found:**
   ```bash
   # Hooks show what's wrong, fix it
   vim src_py/config_models/page.py
   ```

4. **Re-run until passing:**
   ```bash
   just precommit  # Should pass now
   ```

5. **NOW commit (guaranteed to succeed):**
   ```bash
   git add -A
   git commit -m "feat: add new field to PageConfig"
   ```

### Traditional Commit Flow (Reactive)

If you forget to run `just precommit` first:

1. **Stage your changes:**
   ```bash
   git add src_py/config_models/page.py
   ```

2. **Commit (hooks run automatically):**
   ```bash
   git commit -m "feat: add new field to PageConfig"
   ```

3. **If hooks pass:**
   - Commit succeeds
   - Continue with your workflow

4. **If hooks fail:**
   - Commit is blocked
   - Check terminal output for errors
   - Fix the reported issues
   - Stage the fixes
   - Try committing again

### Bypassing Hooks (Use Sparingly)

**⚠️ WARNING: Only use when absolutely necessary.**

```bash
git commit --no-verify -m "message"
```

**Valid reasons to bypass:**
- **Pre-existing issues in OTHER files** (not your code)
  - Example: You modified `precompiler/rules.py`, but bandit warns about `editor/backend/claude_daemon.py` (LOW severity, pre-existing)
  - Solution: Fix your issues, use `--no-verify` for pre-existing ones, document in commit message
- Critical production hotfix
- Fixing broken CI/CD pipeline
- WIP commits on feature branch (must fix before merge)

**Invalid reasons:**
- "Hooks are too slow"
- "I'll fix it later"
- "It's just a small change"
- Laziness or convenience

**When bypassing due to pre-existing issues:**
```bash
# 1. Fix YOUR code issues first
just precommit  # Identify issues

# 2. Fix issues in YOUR modified files
vim src_py/my_file.py

# 3. Verify your fixes
poetry run ruff check src_py/my_file.py
poetry run mypy src_py/my_file.py --strict

# 4. Commit with --no-verify, note why in commit message
git commit --no-verify -m "feat: my changes

Quality fixes applied:
- Fixed ruff UP038 in my_file.py
- Fixed mypy type errors in my_file.py

Note: Used --no-verify for pre-existing bandit warnings in
editor/backend/claude_daemon.py (LOW severity, not modified)"
```

## Updating Hooks

Pre-commit hooks are version-controlled. To update to the latest versions:

```bash
poetry run pre-commit autoupdate
```

This updates the hook versions in `.pre-commit-config.yaml`. Review and test changes before committing.

## Troubleshooting

### Hooks Too Slow

**Problem:** Hooks take >30 seconds to run.

**Solutions:**
- Only commit small, focused changes
- Run `poetry run pre-commit run --files <changed_file>` on specific files first
- Use `git commit --no-verify` for WIP commits (fix before merge)

### MyPy Cache Issues

**Problem:** MyPy reports false errors after refactoring.

**Solution:**
```bash
# Clear MyPy cache
rm -rf .mypy_cache
poetry run pre-commit run mypy-typecheck --all-files
```

### Ruff Auto-fix Conflicts

**Problem:** Ruff auto-fix changes conflict with manual edits.

**Solution:**
```bash
# Run ruff manually first
poetry run ruff check src_py/ --fix
git add -u
git commit
```

### Hook Installation Failed

**Problem:** `pre-commit install` fails.

**Solution:**
```bash
# Reinstall pre-commit
poetry install --sync
poetry run pre-commit install --install-hooks
```

## CI/CD Integration

Pre-commit hooks run locally before commits. The same checks also run in CI/CD via GitHub Actions:

- **Local:** `.pre-commit-config.yaml` + pre-commit
- **CI/CD:** `.github/workflows/quality.yml` + GitHub Actions

Both use identical configurations to ensure consistency.

## Best Practices

### ✅ Do This

- **Always run `just precommit` BEFORE attempting `git commit`**
- Install hooks immediately after cloning the repo
- Run `just precommit` after major refactoring
- Keep commits small and focused to minimize hook runtime
- Fix hook failures immediately before continuing work
- Update hooks regularly with `pre-commit autoupdate`
- Configure IDE integration for real-time feedback
- Use `just quality` for faster checks during development

### ❌ Don't Do This

- Don't commit without running `just precommit` first
- Don't bypass hooks unless absolutely necessary
- Don't commit large files (use Git LFS or external storage)
- Don't commit secrets or private keys
- Don't ignore hook failures ("I'll fix it later")
- Don't disable hooks globally
- Don't assume "small change" means "no issues"

## Quick Reference

### Daily Workflow Commands

```bash
# Before committing (ALWAYS)
just precommit

# During development
just quality           # Faster: lint + typecheck + tests
just lint-fix         # Auto-fix style issues
just format           # Format code

# Commit (after precommit passes)
git add -A
git commit -m "message"

# Emergency bypass (document why!)
git commit --no-verify -m "message (reason for bypass)"
```

### Troubleshooting Commands

```bash
# Run specific hook
poetry run pre-commit run ruff-lint
poetry run pre-commit run mypy-typecheck

# Clear caches
rm -rf .mypy_cache .ruff_cache
poetry run pre-commit clean

# Reinstall hooks
poetry run pre-commit install --install-hooks

# Update hook versions
poetry run pre-commit autoupdate
```

## Further Reading

- [Pre-commit Documentation](https://pre-commit.com/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)
- [MyPy Documentation](https://mypy.readthedocs.io/)
- PROJECT-INTERNAL/GUIDES/PYTHON-ENTERPRISE-CODE-DOCTRINE.md
- PROJECT-INTERNAL/GUIDES/DEVELOPMENT-PRACTICES.md
