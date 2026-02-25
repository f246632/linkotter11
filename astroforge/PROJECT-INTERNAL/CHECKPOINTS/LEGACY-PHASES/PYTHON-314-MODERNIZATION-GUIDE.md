# Python 3.14.2 Modernization Guide for ASTROFORGE

**Status:** 🟢 **ACTIVE PROTOCOL**
**Priority:** 🔴 **MANDATORY**
**Date Created:** 2026-01-27
**Last Updated:** 2026-01-27

---

## Overview

This document mandates the use of Python 3.14.2 features throughout the ASTROFORGE codebase. All Python code MUST be written to leverage the latest Python 3.14.2 improvements, features, and best practices.

**This is a PROTOCOL, not a suggestion.**

---

## Sources

This guide is based on official Python documentation:
- [What's New in Python 3.12](https://docs.python.org/3/whatsnew/3.12.html)
- [What's New in Python 3.13](https://docs.python.org/3/whatsnew/3.13.html)
- [What's New in Python 3.14](https://docs.python.org/3/whatsnew/3.14.html)

---

## PART 1: MANDATORY SYNTAX MODERNIZATIONS

### 1.1 Type Parameter Syntax (PEP 695) - Python 3.12

**MANDATORY for all new generic code.**

**OLD (Python ≤3.11):**
```python
from typing import TypeVar, Generic

T = TypeVar('T')

class Stack(Generic[T]):
    def __init__(self) -> None:
        self.items: list[T] = []

    def push(self, item: T) -> None:
        self.items.append(item)
```

**NEW (Python 3.12+) - USE THIS:**
```python
class Stack[T]:
    def __init__(self) -> None:
        self.items: list[T] = []

    def push(self, item: T) -> None:
        self.items.append(item)
```

**Type Aliases - OLD:**
```python
from typing import TypeAlias

Point: TypeAlias = tuple[float, float]
```

**Type Aliases - NEW - USE THIS:**
```python
type Point = tuple[float, float]
type Point[T] = tuple[T, T]  # Generic version
```

**Benefits:**
- ✅ Clearer scope semantics
- ✅ Lazy evaluation
- ✅ No TypeVar imports needed
- ✅ Forward references work naturally

**ASTROFORGE Usage:**
- `src_py/config_models/` - All Pydantic models with generics
- Any generic utility functions
- Type aliases in shared types

---

### 1.2 F-String Enhancements (PEP 701) - Python 3.12

**MANDATORY for all string formatting.**

**Features Now Available:**

**1. Quote Reuse:**
```python
# OLD - needed to escape or use different quotes
items = ['apple', 'banana']
result = f"Items: {', '.join(items)}"

# NEW - same quotes work
result = f"Items: {", ".join(items)}"
```

**2. Multi-line Expressions with Comments:**
```python
# USE THIS for complex expressions
message = f"""
Total: {
    sum([
        item.price  # Unit price
        * item.quantity  # Number ordered
        for item in cart
    ])
}
"""
```

**3. Nested F-Strings (Unlimited):**
```python
# NOW VALID - use when needed
nested = f"{f"{f"{value}"}"}"
```

**4. Backslashes and Unicode:**
```python
# OLD - couldn't use backslashes
sep = "\n"
result = f"Lines: {sep.join(lines)}"

# NEW - backslashes work directly
result = f"Lines: {"\n".join(lines)}"

# Unicode escapes
result = f"Symbols: {"\N{BLACK HEART SUIT}".join(items)}"
```

**ASTROFORGE Usage:**
- `src_py/generator/` - Template string generation
- Error messages throughout codebase
- Logging formatters
- Debug output

---

### 1.3 Deferred Annotations (PEP 649) - Python 3.14

**CRITICAL: Changes how all type annotations work.**

**What Changed:**
- Annotations are NO LONGER evaluated at class/function definition time
- Stored in special annotate functions
- Evaluated ONLY when accessed via `__annotations__` or `typing.get_type_hints()`

**Forward References - NO QUOTES NEEDED:**

**OLD (Python ≤3.13):**
```python
class Node:
    def __init__(self, value: int, next: 'Node | None' = None):
        self.value = value
        self.next = next
```

**NEW (Python 3.14) - USE THIS:**
```python
class Node:
    def __init__(self, value: int, next: Node | None = None):
        self.value = value
        self.next = next
```

**Accessing Annotations - USE `annotationlib`:**

**DON'T DO THIS:**
```python
annotations = MyClass.__annotations__  # May not work correctly
```

**DO THIS:**
```python
from annotationlib import get_annotations, Format

# Get evaluated annotations (raises errors for undefined names)
annotations = get_annotations(MyClass, format=Format.VALUE)

# Get ForwardRef objects (doesn't evaluate)
annotations = get_annotations(MyClass, format=Format.FORWARDREF)

# Get string representations
annotations = get_annotations(MyClass, format=Format.STRING)
```

**ASTROFORGE Impact:**
- ✅ Pydantic 2.12+ handles this automatically
- ⚠️ Any custom annotation introspection must use `annotationlib`
- ✅ Performance improvement (annotations not evaluated unless needed)

**Action Required:**
- Audit codebase for direct `__annotations__` access
- Replace with `get_annotations()` where found
- Remove string quotes from forward references

---

### 1.4 Bracketless Exception Handling (PEP 758) - Python 3.14

**PREFERRED syntax for multiple exceptions without `as` clause.**

**OLD:**
```python
try:
    connect()
except (TimeoutError, ConnectionRefusedError):
    print('Connection failed')
```

**NEW - USE THIS:**
```python
try:
    connect()
except TimeoutError, ConnectionRefusedError:
    print('Connection failed')
```

**Note:** If using `as`, brackets still required:
```python
except (TimeoutError, ConnectionRefusedError) as e:
    ...
```

**ASTROFORGE Usage:**
- All exception handling in `src_py/generator/`
- File I/O error handling
- Network operations (future)

---

## PART 2: PATHLIB MODERNIZATIONS

### 2.1 New Path Methods - Python 3.12-3.14

**MANDATORY: Use pathlib instead of os.path everywhere.**

#### Path.walk() - Python 3.12

**OLD (os.walk):**
```python
import os

for root, dirs, files in os.walk('/path'):
    for file in files:
        filepath = os.path.join(root, file)
```

**NEW - USE THIS:**
```python
from pathlib import Path

for root, dirs, files in Path('/path').walk():
    for file in files:
        filepath = root / file
```

#### Path.copy() / Path.copy_into() - Python 3.14

**OLD (shutil):**
```python
import shutil

shutil.copy2('source.txt', 'dest.txt')
shutil.copytree('source_dir', 'dest_dir')
```

**NEW - USE THIS:**
```python
from pathlib import Path

Path('source.txt').copy('dest.txt')
Path('source_dir').copy_into('dest_dir')  # Copies into existing directory
```

#### Path.move() / Path.move_into() - Python 3.14

**OLD (shutil):**
```python
import shutil

shutil.move('source.txt', 'dest.txt')
```

**NEW - USE THIS:**
```python
from pathlib import Path

Path('source.txt').move('dest.txt')
Path('source.txt').move_into('dest_dir')
```

#### Path.info - Python 3.14

**Cached stat results:**
```python
path = Path('file.txt')

# Stat is cached automatically
size = path.info.st_size
mtime = path.info.st_mtime
# No second syscall needed
```

#### Path.from_uri() - Python 3.13

**NEW:**
```python
path = Path.from_uri('file:///path/to/file.txt')
```

#### full_match() - Python 3.13

**Glob matching with `**` support:**
```python
# Match full path with wildcards
if Path('/a/b/c.py').full_match('**/*.py'):
    print('Match!')
```

### 2.2 ASTROFORGE Path Modernization

**Files to Update:**
- `src_py/generator/main.py` - File system operations
- `src_py/generator/helpers/*.py` - Path manipulations
- `scripts/validators/*.py` - Config file discovery

**Example - Current Code:**
```python
import os

config_dir = os.path.join(base_path, 'config')
if os.path.exists(config_dir):
    for filename in os.listdir(config_dir):
        filepath = os.path.join(config_dir, filename)
```

**MUST BECOME:**
```python
from pathlib import Path

config_dir = Path(base_path) / 'config'
if config_dir.exists():
    for filepath in config_dir.iterdir():
        ...
```

---

## PART 3: PERFORMANCE-CRITICAL MODERNIZATIONS

### 3.1 Comprehension Inlining (PEP 709) - Python 3.12

**Automatic 2x performance improvement** - comprehensions are now inlined.

**No code changes needed**, but prefer comprehensions over loops:

**PREFER:**
```python
result = [item.process() for item in items if item.valid]
```

**OVER:**
```python
result = []
for item in items:
    if item.valid:
        result.append(item.process())
```

**ASTROFORGE Usage:**
- Data transformations in `src_py/generator/`
- Config processing
- Template data preparation

---

### 3.2 Incremental Garbage Collection - Python 3.14

**Order of magnitude reduction in GC pause times.**

**For long-running processes, configure GC:**
```python
import gc

# Set higher thresholds for larger heaps
gc.set_threshold(10000, 100, 100)

# Or disable automatic GC for critical sections
gc.disable()
# ... critical code ...
gc.collect()
gc.enable()
```

**ASTROFORGE Usage:**
- Generator main loop (processes all sites)
- Large YAML config loading

---

### 3.3 asyncio Performance (Python 3.12-3.13)

**75% faster in some benchmarks.**

**ASTROFORGE currently synchronous**, but consider for:
- Future: Parallel site generation
- Future: Concurrent YAML loading
- Future: Concurrent template rendering

---

## PART 4: STANDARD LIBRARY MODERNIZATIONS

### 4.1 itertools.batched() - Python 3.12

**Process iterables in batches:**

**OLD:**
```python
def batched(iterable, n):
    it = iter(iterable)
    while batch := list(itertools.islice(it, n)):
        yield batch
```

**NEW - USE THIS:**
```python
from itertools import batched

for batch in batched(items, 100):
    process_batch(batch)
```

**Python 3.13 addition - strict mode:**
```python
# Raises if final batch is short
for batch in batched(items, 100, strict=True):
    ...
```

**ASTROFORGE Usage:**
- Batch processing of collection items
- Paginated output generation

---

### 4.2 math.sumprod() - Python 3.12

**Sum of products (dot product):**

**OLD:**
```python
result = sum(a * b for a, b in zip(list1, list2))
```

**NEW - USE THIS:**
```python
import math

result = math.sumprod(list1, list2)
```

**ASTROFORGE Usage:**
- Future: Analytics/statistics features
- Performance benchmarking

---

### 4.3 copy.replace() - Python 3.13

**Immutable updates for dataclasses, namedtuples, etc.:**

**OLD:**
```python
from dataclasses import replace

new_obj = replace(obj, field=new_value)
```

**NEW - USE THIS:**
```python
import copy

new_obj = copy.replace(obj, field=new_value)
```

**Works with:**
- `dataclasses.dataclass`
- `collections.namedtuple`
- `datetime` objects
- `inspect.Signature` / `Parameter`
- `types.SimpleNamespace`
- Code objects

**ASTROFORGE Usage:**
- Config object transformations
- Immutable data updates

---

### 4.4 statistics.kde() - Python 3.13

**Kernel Density Estimation:**

```python
from statistics import kde, kde_random

# Estimate probability density
data = [1.2, 1.5, 1.8, 2.1, 2.5]
density = kde(data, h=0.5)

# Sample from estimated distribution
samples = [kde_random(data, h=0.5) for _ in range(100)]
```

**ASTROFORGE Usage:**
- Future: Analytics features
- Future: User behavior modeling

---

### 4.5 json Module Enhancements - Python 3.14

**Better error messages with exception notes:**

```python
import json

try:
    json.dumps(data)
except TypeError as e:
    # Exception note shows WHERE in nested structure error occurred
    print(e.__notes__)
```

**Color output in CLI:**
```bash
python -m json input.json  # Colored output by default
```

**ASTROFORGE Usage:**
- JSON output for structured data APIs (future)
- Debug output

---

### 4.6 argparse Enhancements - Python 3.13-3.14

**Deprecation warnings:**

**Python 3.13:**
```python
parser.add_argument('--old', deprecated=True)
```

**Python 3.14 - typo suggestions:**
```bash
python script.py --hel
# Did you mean: --help?
```

**ASTROFORGE Usage:**
- `scripts/validators/main.py` - CLI arguments
- Future: Generator CLI enhancements

---

## PART 5: TYPE SYSTEM MODERNIZATIONS

### 5.1 TypedDict with Unpack for **kwargs (PEP 692) - Python 3.12

**Precise typing of keyword arguments:**

**OLD:**
```python
def create_page(**kwargs: str) -> Page:
    ...
```

**NEW - USE THIS:**
```python
from typing import TypedDict, Unpack

class PageConfig(TypedDict):
    title: str
    url: str
    template: str

def create_page(**config: Unpack[PageConfig]) -> Page:
    # Type checker knows exact keys available
    ...
```

**ASTROFORGE Usage:**
- Generator functions with many optional parameters
- Config dictionaries

---

### 5.2 @override Decorator (PEP 698) - Python 3.12

**MANDATORY for all method overrides:**

**OLD:**
```python
class ChildModel(BaseModel):
    def validate(self) -> bool:  # Typo risk
        return True
```

**NEW - USE THIS:**
```python
from typing import override

class ChildModel(BaseModel):
    @override
    def validate(self) -> bool:  # Type checker verifies this exists in BaseModel
        return True

    @override
    def validat(self) -> bool:  # TYPE ERROR: no such method in BaseModel
        return True
```

**ASTROFORGE Usage:**
- All Pydantic model validators
- All class inheritance in codebase

---

### 5.3 TypeIs for Type Narrowing (PEP 742) - Python 3.13

**Better than isinstance checks:**

**OLD:**
```python
def is_str_list(val: list) -> bool:
    return all(isinstance(x, str) for x in val)

# Type checker doesn't know val is list[str] after check
```

**NEW - USE THIS:**
```python
from typing import TypeIs

def is_str_list(val: list) -> TypeIs[list[str]]:
    return all(isinstance(x, str) for x in val)

# Type checker KNOWS val is list[str] after positive check
if is_str_list(items):
    # items: list[str] here
    result = ",".join(items)  # Type checker happy
```

**ASTROFORGE Usage:**
- Type guards for config validation
- Runtime type checking

---

### 5.4 ReadOnly TypedDict (PEP 705) - Python 3.13

**Immutable fields in TypedDict:**

```python
from typing import TypedDict, ReadOnly

class Movie(TypedDict):
    name: ReadOnly[str]  # Cannot be modified
    year: int            # Can be modified
```

**ASTROFORGE Usage:**
- Config schemas where some fields are immutable
- API response types

---

### 5.5 Type Parameter Defaults (PEP 696) - Python 3.13

**Default values for generics:**

```python
from typing import TypeVar

T = TypeVar('T', default=int)

class Container[T = int]:  # Defaults to int if not specified
    value: T
```

**ASTROFORGE Usage:**
- Generic collection wrappers
- Template type parameters

---

## PART 6: ERROR HANDLING IMPROVEMENTS

### 6.1 Better Error Messages - Python 3.12-3.14

**Automatic improvements - no code changes needed.**

**Import suggestions:**
```python
sys.version_info
# NameError: name 'sys' is not defined. Did you forget to import 'sys'?
```

**Instance attribute suggestions:**
```python
class A:
    def __init__(self):
        self.value = 1

    def foo(self):
        x = valu  # NameError: Did you mean: 'self.value'?
```

**Keyword typos:**
```python
"hello".split(max_split=1)
# TypeError: Did you mean 'maxsplit'?
```

**ASTROFORGE Benefit:**
- Faster debugging
- Better developer experience

---

### 6.2 PythonFinalizationError - Python 3.13

**NEW exception for shutdown-blocked operations:**

```python
try:
    os.fork()
except PythonFinalizationError:
    # Interpreter shutting down, can't fork
    pass
```

**ASTROFORGE Usage:**
- Graceful shutdown handling
- Resource cleanup

---

## PART 7: FILE-BY-FILE MODERNIZATION PLAN

### Priority 1: Core Models (src_py/config_models/)

**1. `src_py/config_models/site.py`**
- ✅ DONE: Added HTTPS validation to `SiteConfigModel.site_domain`
- ✅ DONE: Added HTTPS validation to `SocialProfilesModel` URLs
- 🔄 TODO: Add `@override` to all validator methods
- 🔄 TODO: Convert TypeVar generics to PEP 695 syntax (if any)
- 🔄 TODO: Use `TypedDict` with `Unpack` for complex configs

**2. `src_py/config_models/common.py`**
- ✅ DONE: Added HTTPS validation to `OpenGraphImageModel` and `TwitterImageModel`
- 🔄 TODO: Add `@override` decorators
- 🔄 TODO: Convert to PEP 695 type syntax

**3. `src_py/config_models/page.py`**
- 🔄 TODO: Audit for pathlib usage
- 🔄 TODO: Add `@override` decorators
- 🔄 TODO: Use `TypeIs` for type guards

**4. `src_py/config_models/sections/`**
- 🔄 TODO: Update all section models with modern type syntax
- 🔄 TODO: Add `@override` to validators

### Priority 2: Generator (src_py/generator/)

**1. `src_py/generator/main.py`**
- 🔄 TODO: Replace ALL `os.path` with `pathlib.Path`
- 🔄 TODO: Use `Path.walk()` instead of `os.walk()`
- 🔄 TODO: Use `Path.copy()` / `Path.move()` where applicable
- 🔄 TODO: Use f-string enhancements for error messages
- 🔄 TODO: Add `@override` decorators

**2. `src_py/generator/helpers/*.py`**
- 🔄 TODO: Full pathlib modernization
- 🔄 TODO: Use `itertools.batched()` for batch processing
- 🔄 TODO: Use `TypeIs` for runtime type checks
- 🔄 TODO: Modern exception handling (bracketless)

**3. `src_py/generator/jinja_setup.py`**
- 🔄 TODO: Template path handling with pathlib
- 🔄 TODO: Error message improvements with f-strings

### Priority 3: Scripts (scripts/)

**1. `scripts/validators/main.py`**
- 🔄 TODO: Full pathlib migration
- 🔄 TODO: Modern argparse features
- 🔄 TODO: Better error messages

**2. `scripts/precompiler/`**
- 🔄 TODO: pathlib for file operations
- 🔄 TODO: Use `Path.walk()` for directory traversal

### Priority 4: Tests (tests/)

**1. All test files**
- 🔄 TODO: Use `@override` for test method overrides
- 🔄 TODO: pathlib for test file operations
- 🔄 TODO: Modern type hints

---

## PART 8: CODING STANDARDS & PROTOCOLS

### 8.1 MANDATORY Practices

**1. Type Annotations**
- ✅ ALL functions must have type annotations
- ✅ Use PEP 695 syntax for generics
- ✅ Use `TypeIs` for type guards
- ✅ No string quotes for forward references (PEP 649)

**2. Path Operations**
- ✅ ALWAYS use `pathlib.Path`
- ✅ NEVER use `os.path.*`
- ✅ Use `Path.walk()` instead of `os.walk()`
- ✅ Use `Path.copy()` / `Path.move()` instead of `shutil`

**3. String Formatting**
- ✅ ALWAYS use f-strings (not `.format()` or `%`)
- ✅ Use multi-line f-strings with comments for complex expressions
- ✅ Leverage quote reuse and nested f-strings

**4. Exception Handling**
- ✅ Use bracketless syntax for multiple exceptions
- ✅ Catch specific exceptions (not bare `except:`)
- ✅ Use `PythonFinalizationError` for shutdown detection

**5. Inheritance**
- ✅ ALWAYS use `@override` decorator for overridden methods
- ✅ Type checker will enforce this

**6. Comprehensions**
- ✅ PREFER comprehensions over loops (2x faster in 3.12+)
- ✅ Use `itertools.batched()` for batch operations

---

## PART 9: VERIFICATION & ENFORCEMENT

### 9.1 Type Checking

**MANDATORY: mypy must pass with Python 3.14 mode**

```bash
# pyproject.toml already configured:
# [tool.mypy]
# python_version = "3.14"

# Run type checking
poetry run mypy src_py/
```

### 9.2 Linting

**ruff configured for Python 3.14:**

```bash
# pyproject.toml already configured:
# [tool.ruff]
# target-version = "py314"

# Run linter
poetry run ruff check src_py/
```

### 9.3 Formatting

**black configured for Python 3.14:**

```bash
# pyproject.toml already configured:
# [tool.black]
# target-version = ['py314']

# Format code
poetry run black src_py/
```

### 9.4 Code Review Checklist

**Before committing ANY Python code:**

- [ ] Uses `pathlib.Path` (not `os.path`)
- [ ] Uses f-strings (not `.format()`)
- [ ] Has `@override` on method overrides
- [ ] Uses PEP 695 type syntax for generics
- [ ] Uses modern exception handling
- [ ] Has comprehensive type annotations
- [ ] Passes `mypy` type checking
- [ ] Passes `ruff` linting
- [ ] Formatted with `black`

---

## PART 10: MIGRATION TIMELINE

### Phase 1: Infrastructure (COMPLETE ✅)
- ✅ Python 3.14.2 installed
- ✅ pyproject.toml updated
- ✅ poetry.lock regenerated
- ✅ All dependencies installed
- ✅ HTTPS validators added
- ✅ email-validator removed

### Phase 2: Core Models (Week 1)
- [ ] Add `@override` to all model validators
- [ ] Convert type syntax to PEP 695
- [ ] Audit annotation usage
- [ ] Update type hints

### Phase 3: Generator (Week 2)
- [ ] Full pathlib migration
- [ ] Modern f-strings
- [ ] Exception handling updates
- [ ] Performance optimizations

### Phase 4: Scripts & Tests (Week 3)
- [ ] Script modernization
- [ ] Test updates
- [ ] Validation enhancements

### Phase 5: Documentation (Week 4)
- [ ] Update developer guide
- [ ] Code examples
- [ ] Best practices guide

---

## PART 11: BREAKING CHANGES & GOTCHAS

### 11.1 PEP 649 Annotation Changes

**IMPACT:** Code that directly accesses `__annotations__` may break.

**SEARCH FOR:**
```bash
grep -r "__annotations__" src_py/
```

**REPLACE WITH:**
```python
from annotationlib import get_annotations

annotations = get_annotations(obj, format=Format.VALUE)
```

### 11.2 NotImplemented in Boolean Context

**Python 3.14 now raises TypeError:**

```python
# OLD - issued warning
if NotImplemented:
    ...

# NEW - raises TypeError
# FIX: Don't use NotImplemented in boolean context
```

### 11.3 int() No Longer Uses __trunc__()

**Must implement `__int__()` or `__index__()`:**

```python
class MyNumber:
    # OLD - worked via __trunc__()
    def __trunc__(self):
        return 42

    # NEW - need __int__()
    def __int__(self):
        return 42
```

---

## PART 12: FUTURE CONSIDERATIONS

### 12.1 Free-Threading (Experimental in 3.13-3.14)

**NOT YET READY** for ASTROFORGE, but monitor for:
- Parallel site generation
- Concurrent template rendering
- Multi-core YAML parsing

**When stable (Python 3.15+?):**
```bash
python3.15t -m src_py.generator.main  # Free-threaded build
```

### 12.2 JIT Compiler (Experimental in 3.13-3.14)

**AVAILABLE NOW** but experimental:

```bash
# Build with JIT
poetry env use python3.14

# Enable JIT at runtime
PYTHON_JIT=1 poetry run python -m src_py.generator.main
```

**Expected benefits:**
- 3-5% performance improvement
- More in future releases

### 12.3 Multiple Interpreters (PEP 734) - Python 3.14

**Future use cases:**
- Isolate site generation per project
- Plugin system with isolation
- True parallelism without multiprocessing overhead

```python
from concurrent.interpreters import Interpreter

interp = Interpreter()
interp.exec('from src_py.generator.main import generate; generate("project1")')
```

---

## PART 13: RESOURCES & REFERENCES

### Official Documentation
- [Python 3.12 What's New](https://docs.python.org/3/whatsnew/3.12.html)
- [Python 3.13 What's New](https://docs.python.org/3/whatsnew/3.13.html)
- [Python 3.14 What's New](https://docs.python.org/3/whatsnew/3.14.html)
- [PEP 649 - Deferred Annotations](https://peps.python.org/pep-0649/)
- [PEP 695 - Type Parameter Syntax](https://peps.python.org/pep-0695/)
- [PEP 701 - F-String Enhancements](https://peps.python.org/pep-0701/)

### Tools
- **mypy**: Type checking with Python 3.14 support
- **ruff**: Fast linter targeting Python 3.14
- **black**: Code formatter for Python 3.14

---

## SUMMARY

**MANDATORY REQUIREMENTS:**

1. ✅ **Python 3.14.2** is now the ONLY supported version
2. ✅ **pathlib.Path** MUST be used (no `os.path`)
3. ✅ **F-strings** MUST be used (no `.format()`)
4. ✅ **@override** MUST be used on method overrides
5. ✅ **PEP 695 syntax** MUST be used for generics
6. ✅ **Type annotations** MUST be on all functions
7. ✅ **HTTPS validation** MUST be on all URL fields

**This is PROTOCOL. All future code must comply.**

---

**Status:** 🟢 **ACTIVE & ENFORCED**
**Next Review:** 2026-02-27 (monthly)

---

*Last Updated: 2026-01-27*
