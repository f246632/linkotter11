# Python 3.14.2 Quick Reference Card

**Last Updated:** 2026-01-27
**For:** ASTROFORGE Developers

---

## 🔗 Essential Links

### Official Documentation
- **[Python 3.12 What's New](https://docs.python.org/3/whatsnew/3.12.html)** - Type parameters, f-strings, pathlib
- **[Python 3.13 What's New](https://docs.python.org/3/whatsnew/3.13.html)** - REPL, TypeIs, JIT, free-threading
- **[Python 3.14 What's New](https://docs.python.org/3/whatsnew/3.14.html)** - PEP 649, pathlib.copy/move, incremental GC
- **[Pydantic 2.12 Release](https://github.com/pydantic/pydantic/releases/tag/v2.12.0)** - Python 3.14 support

### PEPs (Python Enhancement Proposals)
- **[PEP 649 - Deferred Annotations](https://peps.python.org/pep-0649/)** - No string quotes needed
- **[PEP 695 - Type Parameter Syntax](https://peps.python.org/pep-0695/)** - `class Stack[T]:`
- **[PEP 701 - F-String Enhancements](https://peps.python.org/pep-0701/)** - Quote reuse, multiline
- **[PEP 758 - Bracketless Exceptions](https://peps.python.org/pep-0758/)** - `except A, B:`

### ASTROFORGE Documentation
- **[PYTHON-314-MODERNIZATION-GUIDE.md](./PYTHON-314-MODERNIZATION-GUIDE.md)** - Complete modernization protocol (110 pages)
- **[PHASE-MODERNIZATION-PYTHON314.md](./PHASE-MODERNIZATION-PYTHON314.md)** - Upgrade plan (60 pages)
- **[SUMMARY-PYTHON314-UPGRADE.md](./SUMMARY-PYTHON314-UPGRADE.md)** - Executive summary
- **[AI-INSTRUCTIONS.md](../GUIDES/AI-INSTRUCTIONS.md)** - STATUTE 002 enforcement

---

## ⚡ Quick Syntax Reference

### Type Parameters (PEP 695) - Python 3.12

```python
# OLD
from typing import TypeVar, Generic
T = TypeVar('T')
class Stack(Generic[T]):
    items: list[T]

# NEW - USE THIS
class Stack[T]:
    items: list[T]

# Type aliases
type Point = tuple[float, float]
type GenericPoint[T] = tuple[T, T]
```

### F-Strings (PEP 701) - Python 3.12

```python
# Quote reuse
items = ['a', 'b', 'c']
result = f"Items: {", ".join(items)}"

# Multi-line with comments
total = f"""
Total: {
    sum([
        item.price  # Unit price
        * item.quantity  # Quantity
        for item in cart
    ])
}
"""

# Backslashes work
paths = ['a', 'b']
result = f"Paths: {"\n".join(paths)}"
```

### Deferred Annotations (PEP 649) - Python 3.14

```python
# OLD - needed string quotes
class Node:
    def __init__(self, next: 'Node | None' = None):
        self.next = next

# NEW - no quotes needed
class Node:
    def __init__(self, next: Node | None = None):
        self.next = next
```

### Bracketless Exceptions (PEP 758) - Python 3.14

```python
# OLD
try:
    connect()
except (TimeoutError, ConnectionRefusedError):
    retry()

# NEW - cleaner
try:
    connect()
except TimeoutError, ConnectionRefusedError:
    retry()
```

### Override Decorator (PEP 698) - Python 3.12

```python
from typing import override

class Child(Parent):
    @override  # Type checker verifies this exists in Parent
    def method(self) -> None:
        super().method()
```

### pathlib (Python 3.12-3.14)

```python
from pathlib import Path

# Iteration like os.walk()
for root, dirs, files in Path('.').walk():
    print(root)

# Copy/move (Python 3.14)
Path('source.txt').copy('dest.txt')
Path('source.txt').move('dest.txt')
Path('dir').copy_into('parent/')

# Full match with wildcards (Python 3.13)
if Path('/a/b/c.py').full_match('**/*.py'):
    print('Match!')
```

---

## 🚫 PROHIBITED Patterns

### DON'T USE - os.path

```python
# ❌ DON'T DO THIS
import os
path = os.path.join(base, 'file.txt')
if os.path.exists(path):
    with open(path) as f:
        ...

# ✅ DO THIS
from pathlib import Path
path = Path(base) / 'file.txt'
if path.exists():
    content = path.read_text()
```

### DON'T USE - .format() or %

```python
# ❌ DON'T DO THIS
msg = "Hello {}".format(name)
msg = "Hello %s" % name

# ✅ DO THIS
msg = f"Hello {name}"
```

### DON'T USE - Old TypeVar

```python
# ❌ DON'T DO THIS
from typing import TypeVar, Generic
T = TypeVar('T')
class Container(Generic[T]):
    ...

# ✅ DO THIS
class Container[T]:
    ...
```

### DON'T USE - HTTP URLs

```python
# ❌ DON'T DO THIS
config = {
    "site_domain": "http://example.com"  # ValidationError
}

# ✅ DO THIS
config = {
    "site_domain": "https://example.com"
}
```

---

## ✅ MANDATORY Checklist

Before committing Python code:

- [ ] Uses `pathlib.Path` (not `os.path`)
- [ ] Uses f-strings (not `.format()`)
- [ ] Has `@override` on method overrides
- [ ] Uses PEP 695 type syntax for generics
- [ ] Has type annotations on functions
- [ ] HTTPS on all URL fields
- [ ] Passes `poetry run mypy src_py/`
- [ ] Passes `poetry run ruff check src_py/`
- [ ] Passes `poetry run black --check src_py/`
- [ ] Passes `poetry run pytest tests/`

---

## 🛠️ Useful Tools

### Type Checking
```bash
poetry run mypy src_py/
```

### Linting
```bash
poetry run ruff check src_py/
poetry run ruff check src_py/ --fix  # Auto-fix
```

### Formatting
```bash
poetry run black src_py/
```

### Testing
```bash
poetry run pytest tests/ -v
poetry run pytest tests/ -k "test_name"
```

---

## 📚 Common Patterns

### TypedDict with Unpack

```python
from typing import TypedDict, Unpack

class Config(TypedDict):
    title: str
    url: str

def create_page(**kwargs: Unpack[Config]) -> None:
    # Type checker knows exact keys
    ...
```

### TypeIs for Type Guards

```python
from typing import TypeIs

def is_str_list(val: list) -> TypeIs[list[str]]:
    return all(isinstance(x, str) for x in val)

if is_str_list(items):
    # items: list[str] here
    result = ",".join(items)
```

### Batch Processing

```python
from itertools import batched

for batch in batched(items, 100):
    process_batch(batch)
```

### HTTPS Validation

```python
from pydantic import BaseModel, HttpUrl, field_validator

class Config(BaseModel):
    url: HttpUrl

    @field_validator('url', mode='before')
    @classmethod
    def validate_https(cls, v):
        if v and not str(v).startswith('https://'):
            raise ValueError('Must use HTTPS')
        return v
```

---

## 🔥 Performance Tips

1. **Use comprehensions** (2x faster in 3.12+)
   ```python
   result = [x.process() for x in items if x.valid]
   ```

2. **Use batched() for chunks**
   ```python
   for batch in batched(items, 100):
       ...
   ```

3. **Use pathlib** (cleaner and faster)
   ```python
   files = list(Path('.').glob('**/*.py'))
   ```

4. **Use f-strings** (faster than .format())
   ```python
   msg = f"Value: {value}"
   ```

---

## 🆘 Common Issues

### Issue: Import Error After Upgrade
**Solution:** Clean and reinstall
```bash
just nuclear-clean
poetry install
```

### Issue: Type Checker Errors
**Solution:** Check mypy is using Python 3.14
```bash
poetry run mypy --version
# Should show Python 3.14 in config
```

### Issue: HTTP URL Rejected
**Solution:** Change to HTTPS
```python
# Change http:// to https://
"https://example.com"
```

### Issue: Forward Reference Error
**Solution:** Remove string quotes (PEP 649)
```python
# OLD
def method(self, obj: 'MyClass') -> None:
    ...

# NEW
def method(self, obj: MyClass) -> None:
    ...
```

---

## 📞 Support

**Documentation:**
- Full guide: `PYTHON-314-MODERNIZATION-GUIDE.md`
- Upgrade plan: `PHASE-MODERNIZATION-PYTHON314.md`
- Summary: `SUMMARY-PYTHON314-UPGRADE.md`

**Enforcement:**
- Protocol: `AI-INSTRUCTIONS.md` - STATUTE 002

---

**Remember: This is MANDATORY. All Python code must use Python 3.14.2 features.**

---

*Last Updated: 2026-01-27*
