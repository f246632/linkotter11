"""MODEL diff tools for comparing WebsiteModel instances.

This module provides tools for comparing two WebsiteModel instances and detecting
changes at page, section, and content levels. Useful for:
- Debugging: "Why did this page change?"
- CI/CD: Detecting unexpected MODEL changes
- Release validation: "What changed in this release?"
- Regression testing: Comparing MODELs before/after changes

Example:
    >>> diff_engine = ModelDiff()
    >>> report = diff_engine.diff(old_model, new_model)
    >>> print(f"Pages modified: {len(report.pages_modified)}")
    >>> print(report.to_text_summary())

Architecture:
    ModelDiff performs deep comparison of all MODEL components:
    - Pages (added/removed/modified)
    - URLs (canonical, hreflang, paths)
    - Head tags (meta, OG, Twitter)
    - Sections (structure and content)
    - Breadcrumbs
    - Navigation
    - JSON-LD structured data

Created: 2026-02-11
Work Order: WO-029
Phase: D.4.1
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from src_py.model_builder.model_schema import WebsiteModel


@dataclass
class UrlChange:
    """URL change details.

    Tracks changes in URL components (path, canonical, hreflang).

    Attributes:
        field: The URL field that changed ("path", "canonical", "hreflang")
        old_value: The old URL value
        new_value: The new URL value
    """

    field: str
    old_value: str
    new_value: str

    def __repr__(self) -> str:
        return f"UrlChange({self.field}: {self.old_value!r} → {self.new_value!r})"


@dataclass
class HeadChange:
    """Head tag change details.

    Tracks changes in head tags (title, meta tags, OG tags, Twitter cards).

    Attributes:
        tag: The head tag that changed (e.g., "title", "meta_description", "og_image")
        old_value: The old tag value (None if tag was added)
        new_value: The new tag value (None if tag was removed)
    """

    tag: str
    old_value: str | None
    new_value: str | None

    def __repr__(self) -> str:
        if self.old_value is None:
            return f"HeadChange({self.tag}: ADDED {self.new_value!r})"
        elif self.new_value is None:
            return f"HeadChange({self.tag}: REMOVED {self.old_value!r})"
        else:
            return f"HeadChange({self.tag}: {self.old_value!r} → {self.new_value!r})"


@dataclass
class PropertyChange:
    """Property value change details.

    Tracks changes in section or item properties.

    Attributes:
        property_name: The name of the property that changed
        old_value: The old property value
        new_value: The new property value
        value_type: The type of value ("string", "number", "boolean", "object", "array")
    """

    property_name: str
    old_value: Any
    new_value: Any
    value_type: str

    def __repr__(self) -> str:
        return (
            f"PropertyChange({self.property_name} [{self.value_type}]: "
            f"{self.old_value!r} → {self.new_value!r})"
        )


@dataclass
class ContentChange:
    """Content change within a section.

    Tracks additions, removals, or modifications of content items within sections.

    Attributes:
        change_type: Type of change ("added", "removed", "modified")
        item_id: Identifier for the changed item (None if not applicable)
        old_content: The old content (None if added)
        new_content: The new content (None if removed)
    """

    change_type: str  # "added", "removed", "modified"
    item_id: str | None
    old_content: Any
    new_content: Any

    def __repr__(self) -> str:
        if self.change_type == "added":
            return f"ContentChange(ADDED: {self.new_content!r})"
        elif self.change_type == "removed":
            return f"ContentChange(REMOVED: {self.old_content!r})"
        else:
            return f"ContentChange(MODIFIED: {self.old_content!r} → {self.new_content!r})"


@dataclass
class SectionDiff:
    """Detailed diff for a single section.

    Tracks structure and content changes within a section:
    - Section type changes
    - Property value changes
    - Items added/removed/modified
    - Metadata changes

    Attributes:
        section_id: The section identifier
        type_changed: Tuple of (old_type, new_type) if section type changed, None otherwise
        property_changes: Dictionary of property changes by property name
        items_added: Count of items added to the section
        items_removed: Count of items removed from the section
        items_modified: Count of items modified within the section
        content_changes: List of detailed content changes
    """

    section_id: str
    type_changed: tuple[str, str] | None = None
    property_changes: dict[str, PropertyChange] = field(default_factory=dict)
    items_added: int = 0
    items_removed: int = 0
    items_modified: int = 0
    content_changes: list[ContentChange] = field(default_factory=list)

    def has_changes(self) -> bool:
        """Check if any changes detected in this section."""
        return bool(
            self.type_changed
            or self.property_changes
            or self.items_added
            or self.items_removed
            or self.items_modified
            or self.content_changes
        )

    def __repr__(self) -> str:
        changes = []
        if self.type_changed:
            changes.append(f"type: {self.type_changed[0]} → {self.type_changed[1]}")
        if self.property_changes:
            changes.append(f"{len(self.property_changes)} properties")
        if self.items_added:
            changes.append(f"+{self.items_added} items")
        if self.items_removed:
            changes.append(f"-{self.items_removed} items")
        if self.items_modified:
            changes.append(f"~{self.items_modified} items")
        return f"SectionDiff({self.section_id}: {', '.join(changes)})"


@dataclass
class PageDiff:
    """Detailed diff for a single page.

    Tracks all changes between old and new versions of a page:
    - URL changes (canonical, paths, hreflang)
    - Head tag changes (title, meta, OG, Twitter)
    - Section structure changes
    - Content changes within sections
    - Breadcrumb changes
    - Navigation changes

    Attributes:
        page_id: The page identifier
        url_changes: Dictionary of URL changes by language
        head_changes: Dictionary of head tag changes by language
        sections_added: List of section IDs added to the page
        sections_removed: List of section IDs removed from the page
        sections_modified: List of section IDs modified within the page
        section_diffs: Dictionary of detailed section diffs by section ID
        breadcrumb_changes: Dictionary of breadcrumb changes
        navigation_changes: Dictionary of navigation changes
    """

    page_id: str
    url_changes: dict[str, list[UrlChange]] = field(default_factory=dict)
    head_changes: dict[str, list[HeadChange]] = field(default_factory=dict)
    sections_added: list[str] = field(default_factory=list)
    sections_removed: list[str] = field(default_factory=list)
    sections_modified: list[str] = field(default_factory=list)
    section_diffs: dict[str, SectionDiff] = field(default_factory=dict)
    breadcrumb_changes: dict[str, Any] = field(default_factory=dict)
    navigation_changes: dict[str, Any] = field(default_factory=dict)

    def has_changes(self) -> bool:
        """Check if any changes detected in this page."""
        return bool(
            self.url_changes
            or self.head_changes
            or self.sections_added
            or self.sections_removed
            or self.sections_modified
            or self.breadcrumb_changes
            or self.navigation_changes
        )

    def total_changes(self) -> int:
        """Count total number of changes in this page."""
        count = 0
        count += sum(len(changes) for changes in self.url_changes.values())
        count += sum(len(changes) for changes in self.head_changes.values())
        count += len(self.sections_added)
        count += len(self.sections_removed)
        count += len(self.sections_modified)
        count += len(self.breadcrumb_changes)
        count += len(self.navigation_changes)
        return count


@dataclass
class DiffSummary:
    """High-level diff statistics.

    Provides overview metrics for the comparison between two MODELs.

    Attributes:
        total_pages_old: Number of pages in old MODEL
        total_pages_new: Number of pages in new MODEL
        pages_added_count: Number of pages added
        pages_removed_count: Number of pages removed
        pages_modified_count: Number of pages modified
        pages_unchanged_count: Number of pages unchanged
        total_changes: Total number of changes detected
    """

    total_pages_old: int
    total_pages_new: int
    pages_added_count: int
    pages_removed_count: int
    pages_modified_count: int
    pages_unchanged_count: int
    total_changes: int

    def __repr__(self) -> str:
        return (
            f"DiffSummary("
            f"pages: {self.total_pages_old} → {self.total_pages_new}, "
            f"±{self.pages_added_count}/{self.pages_removed_count}, "
            f"~{self.pages_modified_count}, "
            f"changes: {self.total_changes})"
        )


@dataclass
class DiffReport:
    """Complete diff report between two MODELs.

    Main output of the ModelDiff comparison. Contains all detected changes
    organized by page, with high-level summary statistics.

    Attributes:
        pages_added: Set of page IDs added in new model
        pages_removed: Set of page IDs removed from old model
        pages_modified: Set of page IDs with changes
        page_diffs: Detailed diffs for each modified page
        summary: High-level statistics
        timestamp: When diff was generated (ISO 8601 format)

    Example:
        >>> report = diff_engine.diff(old_model, new_model)
        >>> if report.has_changes():
        ...     print(report.to_text_summary())
        ...     with open('diff.json', 'w') as f:
        ...         f.write(report.to_json())
    """

    pages_added: set[str]
    pages_removed: set[str]
    pages_modified: set[str]
    page_diffs: dict[str, PageDiff]
    summary: DiffSummary
    timestamp: str

    def has_changes(self) -> bool:
        """Check if any changes detected between the two MODELs."""
        return bool(self.pages_added or self.pages_removed or self.pages_modified)

    def to_json(self) -> str:
        """Serialize diff report to JSON.

        Returns:
            JSON string representation of the diff report

        Example:
            >>> json_str = report.to_json()
            >>> with open('diff.json', 'w') as f:
            ...     f.write(json_str)
        """
        data = {
            "timestamp": self.timestamp,
            "summary": {
                "total_pages_old": self.summary.total_pages_old,
                "total_pages_new": self.summary.total_pages_new,
                "pages_added_count": self.summary.pages_added_count,
                "pages_removed_count": self.summary.pages_removed_count,
                "pages_modified_count": self.summary.pages_modified_count,
                "pages_unchanged_count": self.summary.pages_unchanged_count,
                "total_changes": self.summary.total_changes,
            },
            "pages_added": sorted(self.pages_added),
            "pages_removed": sorted(self.pages_removed),
            "pages_modified": sorted(self.pages_modified),
            "page_diffs": {
                page_id: {
                    "page_id": diff.page_id,
                    "url_changes": {
                        lang: [
                            {
                                "field": url_c.field,
                                "old_value": url_c.old_value,
                                "new_value": url_c.new_value,
                            }
                            for url_c in url_changes
                        ]
                        for lang, url_changes in diff.url_changes.items()
                    },
                    "head_changes": {
                        lang: [
                            {
                                "tag": head_c.tag,
                                "old_value": head_c.old_value,
                                "new_value": head_c.new_value,
                            }
                            for head_c in head_changes
                        ]
                        for lang, head_changes in diff.head_changes.items()
                    },
                    "sections_added": diff.sections_added,
                    "sections_removed": diff.sections_removed,
                    "sections_modified": diff.sections_modified,
                    "breadcrumb_changes": diff.breadcrumb_changes,
                    "navigation_changes": diff.navigation_changes,
                }
                for page_id, diff in self.page_diffs.items()
            },
        }
        return json.dumps(data, indent=2)

    def to_text_summary(self) -> str:
        """Generate human-readable summary.

        Returns:
            Multi-line text summary of the diff report

        Example:
            >>> print(report.to_text_summary())
            MODEL Diff Report
            Generated: 2026-02-11T14:30:00

            Summary:
              Pages: 50 → 52 (+2)
              Modified: 5 pages
              Total changes: 23
            ...
        """
        lines = [
            "MODEL Diff Report",
            "=" * 50,
            f"Generated: {self.timestamp}",
            "",
            "Summary:",
            f"  Pages: {self.summary.total_pages_old} → {self.summary.total_pages_new}",
        ]

        if self.summary.pages_added_count > 0:
            lines.append(f"  Added: {self.summary.pages_added_count} pages")
        if self.summary.pages_removed_count > 0:
            lines.append(f"  Removed: {self.summary.pages_removed_count} pages")
        if self.summary.pages_modified_count > 0:
            lines.append(f"  Modified: {self.summary.pages_modified_count} pages")

        lines.append(f"  Unchanged: {self.summary.pages_unchanged_count} pages")
        lines.append(f"  Total changes: {self.summary.total_changes}")

        if self.pages_added:
            lines.append("")
            lines.append("Pages Added:")
            for page_id in sorted(self.pages_added):
                lines.append(f"  + {page_id}")

        if self.pages_removed:
            lines.append("")
            lines.append("Pages Removed:")
            for page_id in sorted(self.pages_removed):
                lines.append(f"  - {page_id}")

        if self.pages_modified:
            lines.append("")
            lines.append("Pages Modified:")
            for page_id in sorted(self.pages_modified):
                diff = self.page_diffs[page_id]
                change_count = diff.total_changes()
                lines.append(f"  ~ {page_id} ({change_count} changes)")

                # Show URL changes
                if diff.url_changes:
                    for lang, url_changes in diff.url_changes.items():
                        for url_change in url_changes:
                            lines.append(
                                f"      [{lang}] URL {url_change.field}: {url_change.old_value} → {url_change.new_value}"
                            )

                # Show head changes
                if diff.head_changes:
                    for lang, head_changes in diff.head_changes.items():
                        for head_change in head_changes:
                            lines.append(
                                f"      [{lang}] Head {head_change.tag}: {head_change.old_value} → {head_change.new_value}"
                            )

                # Show section changes
                if diff.sections_added:
                    lines.append(f"      Sections added: {', '.join(diff.sections_added)}")
                if diff.sections_removed:
                    lines.append(f"      Sections removed: {', '.join(diff.sections_removed)}")
                if diff.sections_modified:
                    lines.append(f"      Sections modified: {', '.join(diff.sections_modified)}")

        return "\n".join(lines)


@dataclass
class ModelDiff:
    """Compare two WebsiteModel instances and generate diff report.

    Performs deep comparison of all MODEL components:
    - Pages (added/removed/modified)
    - URLs (canonical, hreflang, paths)
    - Head tags (meta, OG, Twitter)
    - Sections (structure and content)
    - Breadcrumbs
    - Navigation
    - JSON-LD structured data

    Example:
        >>> diff_engine = ModelDiff()
        >>> report = diff_engine.diff(old_model, new_model)
        >>> print(f"Pages modified: {len(report.pages_modified)}")
        >>> print(report.to_text_summary())
    """

    def diff(
        self,
        old_model: WebsiteModel,
        new_model: WebsiteModel,
        ignore_fields: set[str] | None = None,
    ) -> DiffReport:
        """Generate comprehensive diff report.

        Args:
            old_model: The old WebsiteModel to compare from
            new_model: The new WebsiteModel to compare to
            ignore_fields: Optional set of field names to ignore during comparison

        Returns:
            Complete DiffReport with all detected changes

        Example:
            >>> report = diff_engine.diff(old_model, new_model)
            >>> if report.has_changes():
            ...     print(f"{report.summary.total_changes} changes detected")
        """
        timestamp = datetime.now().isoformat()

        # Find added/removed/modified pages
        old_page_ids = {page.id for page in old_model.pages}
        new_page_ids = {page.id for page in new_model.pages}

        pages_added = new_page_ids - old_page_ids
        pages_removed = old_page_ids - new_page_ids
        pages_common = old_page_ids & new_page_ids

        # Find modified pages and generate detailed diffs
        pages_modified: set[str] = set()
        page_diffs: dict[str, PageDiff] = {}

        old_pages_by_id = {page.id: page for page in old_model.pages}
        new_pages_by_id = {page.id: page for page in new_model.pages}

        for page_id in pages_common:
            old_page = old_pages_by_id[page_id]
            new_page = new_pages_by_id[page_id]

            # Compare pages in detail
            page_diff = self._diff_pages(old_page, new_page, ignore_fields)

            if page_diff.has_changes():
                pages_modified.add(page_id)
                page_diffs[page_id] = page_diff

        # Calculate summary statistics
        total_changes = 0
        for diff in page_diffs.values():
            total_changes += diff.total_changes()

        summary = DiffSummary(
            total_pages_old=len(old_model.pages),
            total_pages_new=len(new_model.pages),
            pages_added_count=len(pages_added),
            pages_removed_count=len(pages_removed),
            pages_modified_count=len(pages_modified),
            pages_unchanged_count=len(pages_common) - len(pages_modified),
            total_changes=total_changes,
        )

        return DiffReport(
            pages_added=pages_added,
            pages_removed=pages_removed,
            pages_modified=pages_modified,
            page_diffs=page_diffs,
            summary=summary,
            timestamp=timestamp,
        )

    def _diff_pages(
        self,
        old_page: Any,
        new_page: Any,
        ignore_fields: set[str] | None = None,
    ) -> PageDiff:
        """Compare two pages in detail.

        Args:
            old_page: Old ResolvedPage instance
            new_page: New ResolvedPage instance
            ignore_fields: Optional set of field names to ignore

        Returns:
            PageDiff with all detected changes
        """
        page_id = old_page.id
        ignore = ignore_fields or set()

        page_diff = PageDiff(page_id=page_id)

        # Compare URLs
        if "url" not in ignore:
            page_diff.url_changes = self._compare_urls(old_page.url, new_page.url)

        # Compare head tags
        if "head" not in ignore:
            page_diff.head_changes = self._compare_head_tags(old_page.head, new_page.head)

        # Compare sections
        if "sections" not in ignore:
            section_diff = self._compare_sections(old_page.sections, new_page.sections)
            page_diff.sections_added = section_diff["added"]
            page_diff.sections_removed = section_diff["removed"]
            page_diff.sections_modified = section_diff["modified"]
            page_diff.section_diffs = section_diff["diffs"]

        # Compare breadcrumbs
        if (
            "breadcrumbs" not in ignore
            and hasattr(old_page, "breadcrumbs")
            and hasattr(new_page, "breadcrumbs")
        ):
            if old_page.breadcrumbs != new_page.breadcrumbs:
                page_diff.breadcrumb_changes = {
                    "old": old_page.breadcrumbs,
                    "new": new_page.breadcrumbs,
                }

        # Compare navigation
        if (
            "navigation" not in ignore
            and hasattr(old_page, "navigation")
            and hasattr(new_page, "navigation")
        ):
            if old_page.navigation != new_page.navigation:
                page_diff.navigation_changes = {
                    "old": old_page.navigation,
                    "new": new_page.navigation,
                }

        return page_diff

    def _compare_urls(self, old_url: Any, new_url: Any) -> dict[str, list[UrlChange]]:
        """Compare URL structures between old and new pages.

        Args:
            old_url: Old ResolvedURL instance
            new_url: New ResolvedURL instance

        Returns:
            Dictionary of URL changes by language
        """
        changes: dict[str, list[UrlChange]] = {}

        # Compare paths for each language
        old_paths = old_url.path if hasattr(old_url, "path") else {}
        new_paths = new_url.path if hasattr(new_url, "path") else {}

        all_langs = set(old_paths.keys()) | set(new_paths.keys())

        for lang in all_langs:
            lang_changes: list[UrlChange] = []

            # Path changes
            old_path = old_paths.get(lang, "")
            new_path = new_paths.get(lang, "")
            if old_path != new_path:
                lang_changes.append(UrlChange(field="path", old_value=old_path, new_value=new_path))

            if lang_changes:
                changes[lang] = lang_changes

        # Canonical changes (single value, not per-language)
        old_canonical = getattr(old_url, "canonical", "") if hasattr(old_url, "canonical") else ""
        new_canonical = getattr(new_url, "canonical", "") if hasattr(new_url, "canonical") else ""
        if old_canonical != new_canonical:
            # Add to first language or create new entry
            first_lang = next(iter(all_langs)) if all_langs else "en"
            if first_lang not in changes:
                changes[first_lang] = []
            changes[first_lang].append(
                UrlChange(field="canonical", old_value=old_canonical, new_value=new_canonical)
            )

        # Hreflang changes (list of dicts)
        old_hreflang = getattr(old_url, "hreflang", []) if hasattr(old_url, "hreflang") else []
        new_hreflang = getattr(new_url, "hreflang", []) if hasattr(new_url, "hreflang") else []
        if old_hreflang != new_hreflang:
            # Add to first language or create new entry
            first_lang = next(iter(all_langs)) if all_langs else "en"
            if first_lang not in changes:
                changes[first_lang] = []
            changes[first_lang].append(
                UrlChange(
                    field="hreflang",
                    old_value=str(old_hreflang),
                    new_value=str(new_hreflang),
                )
            )

        return changes

    def _compare_head_tags(self, old_head: Any, new_head: Any) -> dict[str, list[HeadChange]]:
        """Compare head tag structures between old and new pages.

        Args:
            old_head: Old ResolvedHead instance
            new_head: New ResolvedHead instance

        Returns:
            Dictionary of head tag changes by language
        """
        changes: dict[str, list[HeadChange]] = {}

        # Compare title (dict[str, str])
        old_title = getattr(old_head, "title", {}) if hasattr(old_head, "title") else {}
        new_title = getattr(new_head, "title", {}) if hasattr(new_head, "title") else {}
        all_langs = set(old_title.keys()) | set(new_title.keys())

        for lang in all_langs:
            lang_changes: list[HeadChange] = []

            # Title changes
            old_title_val = old_title.get(lang)
            new_title_val = new_title.get(lang)
            if old_title_val != new_title_val:
                lang_changes.append(
                    HeadChange(tag="title", old_value=old_title_val, new_value=new_title_val)
                )

            # Compare meta tags (for description, etc.)
            old_meta = getattr(old_head, "meta", []) if hasattr(old_head, "meta") else []
            new_meta = getattr(new_head, "meta", []) if hasattr(new_head, "meta") else []

            # Find description meta tags for this language
            old_desc = next(
                (
                    m.get("content")
                    for m in old_meta
                    if m.get("name") == "description" and m.get("lang") == lang
                ),
                None,
            )
            new_desc = next(
                (
                    m.get("content")
                    for m in new_meta
                    if m.get("name") == "description" and m.get("lang") == lang
                ),
                None,
            )

            if old_desc != new_desc:
                lang_changes.append(
                    HeadChange(tag="meta_description", old_value=old_desc, new_value=new_desc)
                )

            # Compare OG tags
            old_og = getattr(old_head, "og", {}).get(lang, {}) if hasattr(old_head, "og") else {}
            new_og = getattr(new_head, "og", {}).get(lang, {}) if hasattr(new_head, "og") else {}

            for og_field in ["og:title", "og:description", "og:image"]:
                old_og_val = old_og.get(og_field)
                new_og_val = new_og.get(og_field)
                if old_og_val != new_og_val:
                    field_name = og_field.replace(":", "_")
                    lang_changes.append(
                        HeadChange(tag=field_name, old_value=old_og_val, new_value=new_og_val)
                    )

            # Compare Twitter tags
            old_twitter = (
                getattr(old_head, "twitter", {}).get(lang, {})
                if hasattr(old_head, "twitter")
                else {}
            )
            new_twitter = (
                getattr(new_head, "twitter", {}).get(lang, {})
                if hasattr(new_head, "twitter")
                else {}
            )

            for twitter_field in [
                "twitter:card",
                "twitter:title",
                "twitter:description",
                "twitter:image",
            ]:
                old_twitter_val = old_twitter.get(twitter_field)
                new_twitter_val = new_twitter.get(twitter_field)
                if old_twitter_val != new_twitter_val:
                    field_name = twitter_field.replace(":", "_")
                    lang_changes.append(
                        HeadChange(
                            tag=field_name, old_value=old_twitter_val, new_value=new_twitter_val
                        )
                    )

            if lang_changes:
                changes[lang] = lang_changes

        # Compare canonical (single value, not per-language)
        old_canonical = getattr(old_head, "canonical", "") if hasattr(old_head, "canonical") else ""
        new_canonical = getattr(new_head, "canonical", "") if hasattr(new_head, "canonical") else ""
        if old_canonical != new_canonical:
            first_lang = next(iter(all_langs)) if all_langs else "en"
            if first_lang not in changes:
                changes[first_lang] = []
            changes[first_lang].append(
                HeadChange(tag="canonical", old_value=old_canonical, new_value=new_canonical)
            )

        return changes

    def _compare_sections(self, old_sections: list[Any], new_sections: list[Any]) -> dict[str, Any]:
        """Compare section lists between old and new pages.

        Sections are compared by index position since ResolvedSection doesn't have unique IDs.

        Args:
            old_sections: List of old ResolvedSection instances
            new_sections: List of new ResolvedSection instances

        Returns:
            Dictionary with added, removed, modified section indices and detailed diffs
        """
        old_count = len(old_sections)
        new_count = len(new_sections)

        added: list[str] = []
        removed: list[str] = []
        modified: list[str] = []
        section_diffs: dict[str, SectionDiff] = {}

        # Sections removed (old has more than new)
        if old_count > new_count:
            for i in range(new_count, old_count):
                removed.append(f"section_{i}")

        # Sections added (new has more than old)
        if new_count > old_count:
            for i in range(old_count, new_count):
                added.append(f"section_{i}")

        # Compare common sections by position
        for i in range(min(old_count, new_count)):
            old_section = old_sections[i]
            new_section = new_sections[i]

            section_id = f"section_{i}"
            section_diff = self._diff_section(old_section, new_section, section_id)

            if section_diff.has_changes():
                modified.append(section_id)
                section_diffs[section_id] = section_diff

        return {
            "added": added,
            "removed": removed,
            "modified": modified,
            "diffs": section_diffs,
        }

    def _diff_section(self, old_section: Any, new_section: Any, section_id: str) -> SectionDiff:
        """Compare two sections in detail.

        Args:
            old_section: Old ResolvedSection instance
            new_section: New ResolvedSection instance
            section_id: Identifier for this section (position-based)

        Returns:
            SectionDiff with all detected changes
        """
        section_diff = SectionDiff(section_id=section_id)

        # Check type change
        old_type = getattr(old_section, "type", None)
        new_type = getattr(new_section, "type", None)
        if old_type != new_type and old_type is not None and new_type is not None:
            section_diff.type_changed = (str(old_type), str(new_type))

        # Compare properties (shallow comparison for now)
        old_dict = old_section.model_dump() if hasattr(old_section, "model_dump") else {}
        new_dict = new_section.model_dump() if hasattr(new_section, "model_dump") else {}

        # Skip comparing certain meta fields
        skip_fields = {"section_id", "type", "data"}

        for key in set(old_dict.keys()) | set(new_dict.keys()):
            if key in skip_fields:
                continue

            old_value = old_dict.get(key)
            new_value = new_dict.get(key)

            if old_value != new_value:
                value_type = (
                    type(new_value).__name__ if new_value is not None else type(old_value).__name__
                )
                section_diff.property_changes[key] = PropertyChange(
                    property_name=key,
                    old_value=old_value,
                    new_value=new_value,
                    value_type=value_type,
                )

        # Compare items/data (if available)
        old_data = getattr(old_section, "data", None)
        new_data = getattr(new_section, "data", None)

        if old_data is not None and new_data is not None:
            # Try to compare structured data
            if isinstance(old_data, dict) and isinstance(new_data, dict):
                # Compare all fields in data dictionary (not just items)
                all_data_keys = set(old_data.keys()) | set(new_data.keys())

                for key in all_data_keys:
                    old_value = old_data.get(key)
                    new_value = new_data.get(key)

                    # Special handling for items list
                    if (
                        key == "items"
                        and isinstance(old_value, list)
                        and isinstance(new_value, list)
                    ):
                        section_diff.items_added = max(0, len(new_value) - len(old_value))
                        section_diff.items_removed = max(0, len(old_value) - len(new_value))

                        # Detailed item comparison
                        for i in range(min(len(old_value), len(new_value))):
                            if old_value[i] != new_value[i]:
                                section_diff.content_changes.append(
                                    ContentChange(
                                        change_type="modified",
                                        item_id=str(i),
                                        old_content=old_value[i],
                                        new_content=new_value[i],
                                    )
                                )

                        # Only count items that actually changed
                        section_diff.items_modified = len(section_diff.content_changes)

                    # Compare other data fields (title, text, etc.)
                    elif old_value != new_value:
                        value_type = (
                            type(new_value).__name__
                            if new_value is not None
                            else type(old_value).__name__
                        )
                        section_diff.property_changes[f"data.{key}"] = PropertyChange(
                            property_name=f"data.{key}",
                            old_value=old_value,
                            new_value=new_value,
                            value_type=value_type,
                        )

        return section_diff
