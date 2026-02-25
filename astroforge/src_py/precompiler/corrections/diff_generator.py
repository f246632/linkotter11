"""Unified diff generation utility.

Creates human-readable diffs in unified diff format for displaying
changes in the Dashboard UI.

This module provides the DiffGenerator class for generating unified diffs
between old and new file content. It handles three primary use cases:
1. New file creation (old_content=None)
2. File modification (old_content present)
3. File deletion (new_content="")

Example:
    >>> diff_gen = DiffGenerator()
    >>> diff = diff_gen.generate_diff(
    ...     old_content="page_id: home\\n",
    ...     new_content="page_id: home\\ntitle:\\n  en: Homepage\\n",
    ...     file_path="pages/home.yaml"
    ... )
    >>> print(diff)
    --- pages/home.yaml
    +++ pages/home.yaml
    @@ -1,1 +1,3 @@
     page_id: home
    +title:
    +  en: Homepage
"""

import difflib


class DiffGenerator:
    """Generates unified diffs for file changes.

    This class provides functionality to create unified diff output that shows
    the differences between original and modified file content. The output follows
    the standard unified diff format with --- and +++ headers.

    The generator handles three scenarios:
    - New file creation: old_content=None shows all lines as additions (+ prefix)
    - File modification: Shows contextual diff with changes highlighted
    - File deletion: new_content="" shows all lines as deletions (- prefix)

    Attributes:
        None (stateless utility class)

    Example:
        Basic modification:
        >>> diff_gen = DiffGenerator()
        >>> old = "line1\\nline2\\n"
        >>> new = "line1\\nline2-modified\\nline3\\n"
        >>> diff = diff_gen.generate_diff(old, new, "test.txt")

        New file creation:
        >>> diff = diff_gen.generate_diff(None, "new content\\n", "new.txt")

        File deletion:
        >>> diff = diff_gen.generate_diff("old content\\n", "", "deleted.txt")
    """

    def generate_diff(
        self,
        old_content: str | None,
        new_content: str,
        file_path: str,
        context_lines: int = 3,
    ) -> str:
        """Generate unified diff between old and new content.

        Creates a unified diff showing the changes between the original file
        content and the new content. The diff includes context lines around
        changes for better readability.

        Args:
            old_content: Original file content. Use None for new file creation.
                When None, all lines in new_content are shown as additions.
            new_content: New file content after changes. Use empty string ""
                for file deletion scenarios.
            file_path: Path to the file being changed. Used in diff headers
                (--- and +++ lines) to identify the file.
            context_lines: Number of unchanged lines to show around each change.
                Defaults to 3 lines of context, which is standard for unified diffs.

        Returns:
            Unified diff string in standard format with --- and +++ headers,
            @@ chunk headers, and +/- prefixed change lines. Returns empty string
            if there are no differences.

        Example:
            >>> gen = DiffGenerator()
            >>> diff = gen.generate_diff(
            ...     old_content="page_id: home\\n",
            ...     new_content="page_id: home\\ntitle:\\n  en: Homepage\\n",
            ...     file_path="pages/home.yaml",
            ...     context_lines=3
            ... )
            >>> print(diff)
            --- pages/home.yaml
            +++ pages/home.yaml
            @@ -1,1 +1,3 @@
             page_id: home
            +title:
            +  en: Homepage

            New file example:
            >>> diff = gen.generate_diff(
            ...     old_content=None,
            ...     new_content="page_id: new\\ntitle:\\n  en: New Page\\n",
            ...     file_path="pages/new.yaml"
            ... )

            File deletion example:
            >>> diff = gen.generate_diff(
            ...     old_content="page_id: old\\n",
            ...     new_content="",
            ...     file_path="pages/old.yaml"
            ... )
        """
        if old_content is None:
            # New file - show all lines as additions
            old_lines: list[str] = []
        else:
            old_lines = old_content.splitlines(keepends=True)

        new_lines = new_content.splitlines(keepends=True)

        # Generate unified diff using Python's difflib
        diff_lines = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=file_path,
            tofile=file_path,
            lineterm="",
            n=context_lines,
        )

        return "\n".join(diff_lines)
