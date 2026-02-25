# Command Reference: `just nuclear-clean`

**Status:** ✅ Available
**Category:** Utilities
**Risk Level:** 🔴 **HIGH** (Destructive operation)

---

## Purpose

The `nuclear-clean` command performs a complete, comprehensive cleanup of:
- All Python caches
- All test caches
- All linter/formatter caches
- All virtual environments
- All Poetry caches
- All node_modules directories
- All lock files
- All build artifacts

This is the "start completely fresh" command.

---

## When to Use

### ✅ **Use `just nuclear-clean` when:**

1. **Before fresh installation**
   - You want to reinstall all dependencies from scratch
   - Example: Upgrading major versions of dependencies

2. **Debugging dependency issues**
   - Conflicting package versions
   - Corrupted cache files
   - "It works on CI but not locally" situations

3. **Storage cleanup**
   - Freeing up disk space
   - Removing accumulated cache files

4. **Environment reset**
   - Switching Python versions
   - After major Poetry upgrades
   - Before handing off project to another developer

5. **CI/CD simulation**
   - Testing "clean build from scratch" scenario
   - Verifying `poetry.lock` is correct

### ❌ **Don't use `just nuclear-clean` for:**

1. **Regular cleaning**
   - Use `just clean` for output directory only

2. **Quick testing**
   - Reinstalling everything takes time (~2 minutes)

3. **During active development**
   - Unnecessarily destructive

---

## Usage

```bash
# Run the nuclear clean
just nuclear-clean

# You'll be prompted for confirmation:
# Continue? (y/N):

# Type 'y' to proceed, 'N' or Enter to cancel
```

---

## What Gets Deleted

### Python Caches

| Item | Description | Recoverable? |
|------|-------------|--------------|
| `__pycache__/` | Compiled Python bytecode | ✅ Yes (auto-regenerated) |
| `*.pyc` files | Compiled Python files | ✅ Yes (auto-regenerated) |
| `*.pyo` files | Optimized bytecode | ✅ Yes (auto-regenerated) |

### Test Caches

| Item | Description | Recoverable? |
|------|-------------|--------------|
| `.pytest_cache/` | Pytest cache | ✅ Yes (auto-regenerated) |

### Linter/Formatter Caches

| Item | Description | Recoverable? |
|------|-------------|--------------|
| `.mypy_cache/` | Type checker cache | ✅ Yes (auto-regenerated) |
| `.ruff_cache/` | Linter cache | ✅ Yes (auto-regenerated) |

### Virtual Environments

| Item | Description | Recoverable? |
|------|-------------|--------------|
| `.venv/` | Poetry virtual environment | ✅ Yes (`poetry install`) |
| Poetry env cache | Poetry's venv cache | ✅ Yes (`poetry install`) |

### Node Dependencies

| Item | Description | Recoverable? |
|------|-------------|--------------|
| `output/*/node_modules/` | NPM packages | ⚠️ Need to run `pnpm install` in each project |
| `output/*/pnpm-lock.yaml` | PNPM lock files | ⚠️ Regenerated on `pnpm install` |

### Build Artifacts

| Item | Description | Recoverable? |
|------|-------------|--------------|
| `*.egg-info/` | Python egg metadata | ✅ Yes (if needed) |
| `dist/` | Distribution files | ✅ Yes (if needed) |
| `build/` | Build directory | ✅ Yes (if needed) |

---

## Step-by-Step Process

The command executes in **10 steps**:

```
Step 1/10: Cleaning Python caches (__pycache__)
Step 2/10: Cleaning compiled Python files (.pyc, .pyo)
Step 3/10: Cleaning pytest cache
Step 4/10: Cleaning mypy cache
Step 5/10: Cleaning ruff cache
Step 6/10: Cleaning node_modules
Step 7/10: Cleaning pnpm lock files
Step 8/10: Removing Poetry virtual environment
Step 9/10: Clearing Poetry cache
Step 10/10: Cleaning egg-info and dist
```

Each step reports success individually.

---

## After Nuclear Clean

### Verification

The command automatically verifies the clean state:

```
📊 Verification:
   Python caches: 0
   Pytest caches: 0
   node_modules: 0
   Virtual envs: 0
```

### Reinstallation

After nuclear clean, reinstall dependencies:

```bash
# Reinstall Python dependencies with Poetry
poetry install

# Verify installation
poetry run python --version
poetry show

# Test the environment
just status
```

---

## Complete Workflow Example

### Scenario: Clean Reset

```bash
# 1. Nuclear clean
just nuclear-clean
# Type 'y' to confirm

# 2. Reinstall dependencies
poetry install

# 3. Verify everything works
just status
just validate-quick

# 4. Generate sites (this will reinstall node packages)
just web
```

### Scenario: Debugging Dependency Conflict

```bash
# 1. Clean everything
just nuclear-clean

# 2. Check poetry.lock is correct
git status poetry.lock
# If modified, you may want to: git restore poetry.lock

# 3. Fresh install
poetry install

# 4. Test
just validate
```

### Scenario: Major Dependency Upgrade

```bash
# 1. Clean current environment
just nuclear-clean

# 2. Update dependency in pyproject.toml
# Edit pyproject.toml: Jinja2 = "^3.2.0"

# 3. Update lock file
poetry lock

# 4. Install new versions
poetry install

# 5. Test
just validate
just web
```

---

## Safety Features

### Confirmation Prompt

The command **ALWAYS** prompts for confirmation before executing:

```
⚠️  WARNING: This will delete:
   - All Python caches (__pycache__, .pyc, .pyo)
   - All test caches (.pytest_cache)
   - All linter caches (.mypy_cache, .ruff_cache)
   - All Poetry virtual environments (.venv)
   - All Poetry caches
   - All node_modules in output/
   - All pnpm lock files
   - All egg-info and dist directories

Continue? (y/N):
```

**Press 'y' to proceed, any other key to cancel.**

### Git-Ignored Items Only

All items deleted by `nuclear-clean` are:
- ✅ Listed in `.gitignore`
- ✅ Auto-regenerated by tools
- ✅ Not source code or configurations

**No risk of deleting important files.**

---

## Performance Impact

### Typical Cleanup Time

| Step | Time |
|------|------|
| Scanning for caches | ~5 seconds |
| Deleting Python caches | ~2 seconds |
| Deleting node_modules | ~10 seconds |
| Removing Poetry venv | ~2 seconds |
| Clearing Poetry cache | ~1 second |
| **Total** | **~20 seconds** |

### Reinstallation Time

| Step | Time |
|------|------|
| `poetry install` | ~30 seconds |
| `just web` (first run) | ~2 minutes |
| **Total** | **~2.5 minutes** |

### Disk Space Freed

Typical project:
- Python caches: ~50MB
- node_modules: ~2GB
- Poetry venv: ~130MB
- Misc caches: ~20MB
- **Total**: ~2.2GB freed

---

## Comparison with Other Clean Commands

| Command | What It Cleans | When to Use |
|---------|----------------|-------------|
| `just clean` | Only `output/` directory | Quick cleanup between generations |
| `just nuclear-clean` | **EVERYTHING** | Fresh start, debugging, major upgrades |
| `poetry env remove --all` | Only Poetry venv | Switch Python versions |
| `rm -rf output/` | Only output | Manual clean (not recommended) |

---

## Related Commands

### Before Nuclear Clean

```bash
# Check what's installed
just status
poetry show

# Save any uncommitted changes
git status
git stash
```

### After Nuclear Clean

```bash
# Reinstall
poetry install

# Verify
just status
just poetry-info

# Test
just validate-quick
```

---

## Troubleshooting

### "Permission Denied" Errors

```bash
# If you get permission errors, try with elevated permissions
sudo just nuclear-clean
```

### "Command Not Found" After Clean

```bash
# The venv was deleted, reinstall:
poetry install

# Then commands work again:
just status
```

### Some Files Still Present

```bash
# Some caches may be protected or in use
# Close all terminals/IDEs that might be using the venv
# Then run nuclear-clean again
```

---

## Best Practices

### 1. Commit Before Cleaning

```bash
git status
# If you have uncommitted changes:
git add -A
git commit -m "WIP: before nuclear clean"

# Then clean:
just nuclear-clean
```

### 2. Update poetry.lock First

```bash
# If you updated dependencies:
poetry lock
git add poetry.lock
git commit -m "chore: update dependencies"

# Then clean and reinstall:
just nuclear-clean
poetry install
```

### 3. Document Why You're Cleaning

```bash
# In your commit message or notes, document:
# "Ran nuclear clean to fix [specific issue]"
```

---

## FAQ

**Q: Will I lose my code?**
A: No. Only caches and generated files are deleted. All source code remains.

**Q: Will I lose my generated sites?**
A: No. Only `node_modules` inside `output/` is deleted. The generated sites remain. You'll need to run `pnpm install` if you want to serve them.

**Q: How often should I run this?**
A: Rarely. Only when you need a completely fresh environment. For normal development, use `just clean`.

**Q: Can I run this in CI/CD?**
A: Yes, but it's unnecessary. CI/CD starts fresh anyway.

**Q: What if I accidentally ran it?**
A: Just run `poetry install` to restore your environment.

**Q: Does it delete `poetry.lock`?**
A: No. `poetry.lock` is preserved. Only the installed packages are deleted.

---

## Summary

```bash
# Nuclear clean in one command:
just nuclear-clean

# Then reinstall:
poetry install

# That's it! You're back to a pristine environment.
```

**Use responsibly. This is a powerful cleanup tool.** 🧨

---

*Last Updated: 2026-01-27*
