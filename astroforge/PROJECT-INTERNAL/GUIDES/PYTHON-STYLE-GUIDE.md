# Python Code Style Guide

**Status:** Active
**Purpose:** This document defines the standards and best practices for writing Python code. The goal is to ensure that all code is consistent, readable, type-safe, and robust. Adherence to these rules is crucial for the long-term maintainability of projects using this technology stack.

---

## **1. Code Quality Tools**

Python is dynamic, which makes tooling essential for maintaining sanity at scale. We rely on three fundamental tools.

### **1.1. Formatting: `black` & `isort`**

We do not debate PEP 8 compliance manually. We use the "uncompromising code formatter."

*   **Tools:** `black` (code formatting) and `isort` (import sorting).
*   **Configuration:** Centralized in `pyproject.toml`.
*   **Rule:** Before every `git commit`, the developer is required to run the formatter. The CI pipeline will reject any code that differs from the `black` output.

### **1.2. Linting: `ruff`**

Ruff is our high-performance linter that replaces Flake8, Pylint, and others. It catches bugs, simplifies code, and enforces modern Python standards.

*   **Tool:** `ruff`
*   **Configuration:** Rules defined in `pyproject.toml`.
*   **Rule:** CI treats warnings as errors. Zero tolerance for unused imports, undefined variables, or complexity violations.

### **1.3. Static Type Checking: `mypy`**

Python is dynamically typed, but **Enterprise Python is Statically Typed**.

*   **Tool:** `mypy`
*   **Rule:** Strict mode is enabled (`strict = true`).
*   **Requirement:** Every function signature must be fully annotated. `Any` is forbidden unless explicitly justified with a comment.

---

## **2. Idiomatic Code Patterns**

Adopting "Pythonic" patterns makes code faster and more readable.

### **2.1. Iteration Over Indexing**

Direct indexing is brittle and "C-style."

*   **Problem:** Using `range(len())` to access items.
*   **Solution:** Iterate directly or use `enumerate`.

*   **Bad Example (avoid):**
    ```python
    items = ["a", "b", "c"]
    for i in range(len(items)):
        print(f"Item: {items[i]}")
    ```

*   **Good Example:**
    ```python
    items = ["a", "b", "c"]

    # Just the item
    for item in items:
        print(f"Item: {item}")

    # Index and item
    for index, item in enumerate(items):
        print(f"Item at {index}: {item}")
    ```

### **2.2. Context Managers for Resources**

Never manually manage resource handles (files, sockets, locks).

*   **Problem:** `open()` calls without `with`, risking file handle leaks if errors occur.
*   **Solution:** Use the `with` statement (Context Managers).

*   **Bad Example (avoid):**
    ```python
    f = open("config.txt", "r")
    content = f.read()
    f.close() # Might not run if read() raises an error
    ```

*   **Good Example:**
    ```python
    with open("config.txt", "r", encoding="utf-8") as f:
        content = f.read()
    # Automatically closed here, even on error
    ```

### **2.3. Data Classes Instead of Dictionaries**

Passing "mystery dictionaries" around the codebase destroys discoverability and type safety.

*   **Problem:** Using `dict` for structured data.
*   **Solution:** Use `@dataclass` (std lib) or `pydantic.BaseModel`.

*   **Bad Example (avoid):**
    ```python
    def create_user(name: str) -> dict:
        return {"name": name, "active": True}

    # Consumer has to guess keys
    user = create_user("Alice")
    print(user["nmae"]) # Runtime KeyError
    ```

*   **Good Example:**
    ```python
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class UserConfig:
        name: str
        active: bool = True

    def create_user(name: str) -> UserConfig:
        return UserConfig(name=name)

    user = create_user("Alice")
    print(user.name) # Type checked and auto-completed
    ```

### **2.4. Comprehensions over `map`/`filter`**

While Python supports functional primitives, List/Dict comprehensions are more readable and generally faster in CPython.

*   **Bad Example (avoid):**
    ```python
    numbers = [1, 2, 3, 4]
    evens = list(filter(lambda x: x % 2 == 0, numbers))
    squared = list(map(lambda x: x**2, evens))
    ```

*   **Good Example:**
    ```python
    numbers = [1, 2, 3, 4]
    squared_evens = [n**2 for n in numbers if n % 2 == 0]
    ```

---

## **3. Error Handling: Explicit Exceptions**

*   **Rule:** Never catch `Exception` or `BaseException` directly (known as "Pokemon Exception Handling"—gotta catch 'em all).
*   **Rationale:** It hides syntax errors, keyboard interrupts, and bugs you didn't intend to catch.
*   **Correct approach:** Catch specific errors. Chain exceptions using `from e`.

*   **Bad Example (Forbidden):**
    ```python
    try:
        process_data()
    except:
        print("Something went wrong") # But what?!
    ```

*   **Good Example:**
    ```python
    class DataProcessingError(Exception):
        """Custom domain exception."""

    def run_job() -> None:
        try:
            process_data()
        except (ValueError, IndexError) as e:
            logger.error("Data corruption detected")
            # Wrap low-level error in domain error, preserving stack trace
            raise DataProcessingError("Failed to process user input") from e
    ```
