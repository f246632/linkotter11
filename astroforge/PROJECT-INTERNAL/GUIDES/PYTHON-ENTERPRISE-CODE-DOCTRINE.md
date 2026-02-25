# Python Enterprise Code Doctrine

**Document Class:** 001-01/25-GUIDE
**Version:** 1.0
**Date:** 2026-02-02
**Scope:** Binding standards for all Python development in TEJL projects

---

## PREAMBLE: THE DYNAMIC TRAP

**Problem Statement:**

Python's flexibility is its greatest strength and its greatest weakness in enterprise systems. Without strict discipline, Python codebases devolve into "Spaghetti Scripts" where types are unknown, dictionaries are passed implicitly, and runtime errors explode in production.

**Our Solution:**

We write **Rigid Python**. We leverage modern tooling (Type Hinting, Pydantic) to bring the safety guarantees of static languages to Python, while retaining its expressiveness.

---

## ARTICLE 1: THE PRIME DIRECTIVE

**"Explicit is better than Implicit."** (The Zen of Python)

Every line of code must be transparent about:
1.  What types it accepts.
2.  What types it returns.
3.  What errors it raises.

**Therefore:**
**Type hints are not documentation—they are code.**
**Dictionaries are for maps, not for objects.**
**Magic methods (`__getattr__`, etc.) are forbidden in business logic.**

---

## ARTICLE 2: SINGLE RESPONSIBILITY & MODULES

### 2.1 Module Responsibility

A `.py` file is a module. It should contain related classes/functions for **one** logical concept.

*   **Bad:** `utils.py` (The dumping ground of unwanted functions).
*   **Good:** `string_utils.py`, `date_formatter.py`.

### 2.2 Function Purity

Separate I/O from Logic.

✅ **GOOD:**
```python
def calculate_discount(cart: Cart, rule: DiscountRule) -> Decimal:
    """Pure logic. No DB calls. Testable in memory."""
    if rule.applies(cart):
        return cart.total * rule.multiplier
    return Decimal(0)
```

❌ **BAD:**
```python
def calculate_discount(cart_id: str) -> Decimal:
    """Impure. Hard to test. Coupled to DB."""
    cart = database.get_cart(cart_id) # I/O
    rule = database.get_rules()       # I/O
    # logic mixed with IO
```

---

## ARTICLE 3: EXPLICIT STATE & TYPING

### 3.1 Use Enums, Not Strings

**Problem:** "Magic strings" cause typos that are only caught at runtime.

❌ **BAD:**
```python
def set_status(user, status):
    # What are valid statuses? "active"? "Active"? "ONLINE"?
    if status == "active":
        ...
```

✅ **GOOD:**
```python
from enum import Enum, auto

class UserStatus(Enum):
    ACTIVE = auto()
    SUSPENDED = auto()
    ARCHIVED = auto()

def set_status(user: User, status: UserStatus) -> None:
    if status is UserStatus.ACTIVE:
        ...
```

### 3.2 Optional is Not Default

In Python, `None` is often used as a default. It must be explicit.

❌ **BAD:**
```python
def find_item(name: str): # Returns Item or None? Mypy doesn't know.
    if found: return item
    return None
```

✅ **GOOD:**
```python
from typing import Optional

def find_item(name: str) -> Optional[Item]:
    # Mypy forces you to handle the None case later
    ...
```

---

## ARTICLE 4: DATA VALIDATION AT THE EDGES

In Enterprise Python, we do not trust data. We use **Pydantic** to enforce schemas at the entry points (API, CLI, File Read).

### 4.1 Parse, Don't Validate

Do not write functions that check `if "key" in data`. Parse the data into a model. If it fails, it fails early.

❌ **BAD:**
```python
def process_config(config: dict):
    host = config.get("host", "localhost")
    port = config.get("port") # Might be None? String? Int?
    if not isinstance(port, int):
        raise ValueError("Bad port")
```

✅ **GOOD:**
```python
from pydantic import BaseModel, Field

class ServiceConfig(BaseModel):
    host: str = "localhost"
    port: int = Field(..., gt=1024, lt=65535)

def process_config(raw_data: dict):
    # Validates types, ranges, and presence immediately
    config = ServiceConfig(**raw_data)
    connect(config.host, config.port)
```

---

## ARTICLE 5: ERROR HANDLING DOCTRINE

### 5.1 The "Look Before You Leap" (LBYL) Fallacy

Python prefers **EAFP** (Easier to Ask for Forgiveness than Permission) for atomicity.

❌ **BAD (Race Condition Prone):**
```python
import os
if os.path.exists(file_path):
    # File could be deleted by another process right here!
    os.remove(file_path)
```

✅ **GOOD (Atomic):**
```python
import os
try:
    os.remove(file_path)
except FileNotFoundError:
    pass # Goal achieved (file is gone)
```

### 5.2 No Silent Failures

❌ **FORBIDDEN:**
```python
try:
    do_critical_work()
except Exception:
    pass # The software is now in an undefined state.
```

✅ **REQUIRED:**
Always log exceptions with stack traces.

```python
import logging
logger = logging.getLogger(__name__)

try:
    do_critical_work()
except Exception:
    logger.exception("Critical work failed unexpected")
    raise # Re-raise unless you can actually fix the problem here
```

---

## ARTICLE 6: MUTABLE DEFAULTS (THE CLASSIC TRAP)

### 6.1 Forbidden Pattern

Never use mutable types (`list`, `dict`, `set`) as default arguments. They are initialized **once** at module load time, not per function call.

❌ **CATASTROPHIC:**
```python
def add_student(name: str, roster: list = []):
    roster.append(name)
    return roster

print(add_student("Alice")) # ['Alice']
print(add_student("Bob"))   # ['Alice', 'Bob'] !! Shared state bug
```

✅ **CORRECT:**
```python
def add_student(name: str, roster: list[str] | None = None):
    if roster is None:
        roster = []
    roster.append(name)
    return roster
```

---

## ARTICLE 7: NAMING CONVENTIONS

### 7.1 Snake Case Everything (Almost)
*   Variables/Functions: `snake_case`
*   Classes/Exceptions: `PascalCase`
*   Constants: `UPPER_CASE`

### 7.2 Private Members
Python has no true private variables. We use the underscore convention rigorously.
*   `_internal_method`: "Do not touch this from outside."
*   `__double_underscore`: Avoid (name mangling is usually overkill), unless preventing inheritance collisions.

### 7.3 Revealing Intent
❌ `val`, `res`, `df` (unless inside a 3-line lambda).
✅ `user_input`, `search_result`, `transactions_dataframe`.

---

## ARTICLE 8: TESTING DOCTRINE

### 8.1 Framework: `pytest`

`unittest` (class-based) is legacy. Use `pytest`.

### 8.2 Fixtures over `setUp`

Fixtures allow for modular, reusable, and explicit dependency injection in tests.

✅ **GOOD:**
```python
@pytest.fixture
def db_connection():
    conn = connect_db()
    yield conn
    conn.close() # Teardown

def test_user_creation(db_connection):
    # db_connection is injected automatically
    create_user(db_connection, "Alice")
    assert user_exists(db_connection, "Alice")
```

### 8.3 Parametrization

Don't write loops inside tests. Use `@pytest.mark.parametrize`.

✅ **GOOD:**
```python
@pytest.mark.parametrize("input_str,expected", [
    ("hello", "HELLO"),
    ("World", "WORLD"),
    ("", ""),
])
def test_upper(input_str, expected):
    assert input_str.upper() == expected
```

---

## ARTICLE 9: MODULE ORGANIZATION

### 9.1 Circular Imports

Circular imports in Python are a sign of poor architectural layering.

**Rule:** Dependencies flow **down**.
*   `api/` depends on `services/`
*   `services/` depends on `domain/`
*   `domain/` depends on **nothing** (Pure data/logic).

If `domain` tries to import `services` (e.g., to save itself), you have violated the architecture. Use Dependency Injection or Signals.

---

## ARTICLE 10: DEPENDENCY MANAGEMENT

### 10.1 Environment Isolation

*   **Rule:** No project runs on the system python (`/usr/bin/python`).
*   **Tool:** Use `poetry` or `uv` for strict dependency resolution and virtual environment management.
*   **Lockfiles:** `poetry.lock` or `uv.lock` must be committed. This ensures the production build uses the *exact* same library versions as the dev environment.

---

## ARTICLE 11: CODE REVIEW CHECKLIST

Before submitting code:

1.  **Type Check:** Does `mypy` pass in strict mode?
2.  **Formatting:** Did `ruff format` run?
3.  **Complexity:** Are there any functions over 50 lines? (Refactor them).
4.  **Safety:** Are mutable defaults avoided? Are all exceptions typed?
5.  **Docs:** Do public functions have docstrings (Google Style)?

---

## ARTICLE 12: ANTI-PATTERNS (FORBIDDEN)

### 12.1 Star Imports
❌ `from module import *`
Pollutes the namespace. Makes it impossible to know where names come from. Breaks static analysis.

### 12.2 `**kwargs` Abuse
❌ `def process(**kwargs):`
Unless you are writing a decorator or a proxy, avoid `**kwargs`. It hides the API contract. Explicit arguments with type hints are required.

### 12.3 Global State
❌ `GLOBAL_CACHE = {}` at the top level.
Makes testing impossible (tests leak into each other). Use a Class or Dependency Injection.

---

**Approved by:**
Board for Standardization and Development, TEJL d.o.o.

**Effective Date:** 2026-02-02

**Revision History:**
- v1.0 (2026-02-02): Initial doctrine for Enterprise Python
