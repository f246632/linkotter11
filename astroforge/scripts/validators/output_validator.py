"""
Output Validator Module

Validates generated website output for:
- All pages exist for all languages
- Language switcher links are correct
- All URL parts are translated
- Canonical and hreflang tags are correct
"""
import logging
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from .validation_logger import ValidationResult


class HrefLangParser(HTMLParser):
    """Parser to extract canonical and hreflang tags from HTML."""

    def __init__(self):
        super().__init__()
        self.canonical: str | None = None
        self.hreflangs: dict[str, str] = {}
        self.x_default: str | None = None
        self.lang_switcher_links: list[str] = []
        self.in_lang_switcher = False
        self.page_lang: str | None = None
        self.internal_links: list[str] = []  # All internal links in the page

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        attrs_dict = dict(attrs)

        # Get page language from <html lang="...">
        if tag == "html" and "lang" in attrs_dict:
            self.page_lang = attrs_dict["lang"]

        # Parse link tags
        if tag == "link":
            rel = attrs_dict.get("rel", "")
            href = attrs_dict.get("href", "")
            hreflang = attrs_dict.get("hreflang", "")

            if rel == "canonical":
                self.canonical = href
            elif rel == "alternate" and hreflang:
                if hreflang == "x-default":
                    self.x_default = href
                else:
                    self.hreflangs[hreflang] = href

        # Detect language switcher
        if tag == "div":
            class_attr = attrs_dict.get("class", "")
            if "lang-switcher" in class_attr:
                self.in_lang_switcher = True

        # Capture links in language switcher
        if self.in_lang_switcher and tag == "a":
            href = attrs_dict.get("href", "")
            if href:
                self.lang_switcher_links.append(href)

        # Capture all internal links (for broken link detection)
        if tag == "a":
            href = attrs_dict.get("href", "")
            if href and href.startswith("/") and not href.startswith("//"):
                self.internal_links.append(href)

    def handle_endtag(self, tag: str):
        if tag == "div":
            self.in_lang_switcher = False


class OutputValidator:
    """Validates generated website output."""

    def __init__(
        self,
        output_dir: str,
        site_domain: str,
        languages: list[str],
        default_language: str,
        logger: logging.Logger,
        is_demo_project: bool = False,
    ):
        """
        Initialize the output validator.

        Args:
            output_dir: Path to the generated website output
            site_domain: Site domain from config (e.g., https://example.com)
            languages: List of language codes
            default_language: Default language code (first in list)
            logger: Logger instance
            is_demo_project: If True, skip broken link validation (for demo/showcase projects)
        """
        self.output_dir = output_dir
        self.site_domain = site_domain.rstrip("/")
        self.languages = languages
        self.default_language = default_language
        self.logger = logger
        self.is_demo_project = is_demo_project
        self.all_pages: dict[str, dict[str, str]] = {}  # url -> {lang: file_path}

    def validate_all(self) -> ValidationResult:
        """
        Run all output validations.

        Returns:
            ValidationResult with all issues found.
        """
        result = ValidationResult()

        self.logger.info("\n" + "=" * 60)
        self.logger.info("  OUTPUT VALIDATION")
        self.logger.info("=" * 60)

        # 1. Discover all generated pages
        discover_result = self._discover_pages()
        result.merge(discover_result)

        if not self.all_pages:
            self.logger.error("No pages found in output directory")
            return result

        # 2. Validate pages exist for all languages
        pages_result = self._validate_page_existence()
        result.merge(pages_result)

        # 3. Validate canonical and hreflang tags
        seo_result = self._validate_seo_tags()
        result.merge(seo_result)

        # 4. Validate language switcher
        switcher_result = self._validate_language_switcher()
        result.merge(switcher_result)

        # 5. Validate URL translations
        url_result = self._validate_url_translations()
        result.merge(url_result)

        # 6. Validate default language pages don't have language prefix
        prefix_result = self._validate_default_language_prefix()
        result.merge(prefix_result)

        # 7. Validate hreflang tags point to correct pages (not homepage)
        hreflang_result = self._validate_hreflang_correctness()
        result.merge(hreflang_result)

        # 8. Validate language switcher points to same content
        switcher_content_result = self._validate_language_switcher_same_content()
        result.merge(switcher_content_result)

        # 9. Validate internal links point to existing pages
        internal_links_result = self._validate_internal_links()
        result.merge(internal_links_result)

        # 10. Validate sections have content (no empty grids/layouts)
        empty_sections_result = self._validate_empty_sections()
        result.merge(empty_sections_result)

        # 11. Validate breadcrumb language consistency
        breadcrumb_result = self._validate_breadcrumb_language()
        result.merge(breadcrumb_result)

        return result

    def _discover_pages(self) -> ValidationResult:
        """Discover all generated HTML pages."""
        result = ValidationResult()

        self.logger.info("\n--- Discovering Generated Pages ---")

        if not os.path.exists(self.output_dir):
            result.add_error("OUTPUT", f"Output directory not found: {self.output_dir}")
            return result

        html_files = list(Path(self.output_dir).rglob("*.html"))

        for html_file in html_files:
            # Get relative path from output dir
            rel_path = html_file.relative_to(self.output_dir)
            url_path = "/" + str(rel_path.parent).replace("\\", "/")
            if url_path == "/.":
                url_path = "/"
            else:
                url_path = url_path.rstrip("/") + "/"

            # Determine language from path
            lang = self._detect_language_from_path(url_path)

            if url_path not in self.all_pages:
                self.all_pages[url_path] = {}
            self.all_pages[url_path][lang] = str(html_file)

        self.logger.info(f"  Found {len(html_files)} HTML pages")
        result.add_pass()

        return result

    def _detect_language_from_path(self, url_path: str) -> str:
        """Detect language code from URL path."""
        parts = url_path.strip("/").split("/")
        if parts and parts[0] in self.languages:
            return parts[0]
        return self.default_language

    def _validate_page_existence(self) -> ValidationResult:
        """Validate that pages exist for all configured languages.

        Uses hreflang tags to properly group translated pages together,
        handling cases where slugs are translated (e.g., /tags/ vs /hr/oznake/).
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Page Existence Across Languages ---")

        # Build page groups using hreflang tags
        # Each group contains pages that are translations of each other
        page_groups: dict[str, dict[str, str]] = {}  # canonical_key -> {lang: url_path}
        processed_pages: set[str] = set()

        for url_path, lang_files in self.all_pages.items():
            if url_path in processed_pages:
                continue

            for lang, file_path in lang_files.items():
                # Parse hreflang tags from this page
                try:
                    with open(file_path, encoding="utf-8") as f:
                        html_content = f.read()
                    parser = HrefLangParser()
                    parser.feed(html_content)
                except Exception:
                    continue

                if parser.hreflangs:
                    # Use hreflang tags to determine page equivalents
                    # The canonical URL of the default language version is the group key
                    x_default = parser.x_default
                    if not x_default:
                        # Fall back to default language hreflang
                        x_default = parser.hreflangs.get(self.default_language, parser.canonical)

                    if x_default:
                        # Normalize to just the path
                        group_key = self._url_to_path(x_default)

                        if group_key not in page_groups:
                            page_groups[group_key] = {}

                        # Add all hreflang versions to this group
                        for href_lang, href_url in parser.hreflangs.items():
                            href_path = self._url_to_path(href_url)
                            page_groups[group_key][href_lang] = href_path
                            processed_pages.add(href_path)

                        processed_pages.add(url_path)
                        break  # Only need to process one version per group

        # For pages without hreflang tags, fall back to path-based grouping
        for url_path in self.all_pages.keys():
            if url_path not in processed_pages:
                base_path = self._get_base_path(url_path)
                detected_lang = self._detect_language_from_path(url_path)

                if base_path not in page_groups:
                    page_groups[base_path] = {}
                page_groups[base_path][detected_lang] = url_path
                processed_pages.add(url_path)

        # Check each page group has all languages
        for group_key, langs_map in page_groups.items():
            langs = set(langs_map.keys())
            missing = set(self.languages) - langs
            if missing:
                result.add_error(
                    "PAGE_EXIST",
                    f"Page group '{group_key}' missing language versions: {list(missing)}",
                    suggestion=f"Generate page for missing languages. Found: {langs_map}",
                )
            else:
                result.add_pass()

        self.logger.info(
            f"  Validated {len(page_groups)} page groups across {len(self.languages)} languages"
        )

        return result

    def _url_to_path(self, url: str) -> str:
        """Extract path from a URL, removing domain."""
        if url.startswith(("http://", "https://")):
            parsed = urlparse(url)
            return parsed.path
        return url

    def _get_base_path(self, url_path: str) -> str:
        """Get the base path without language prefix."""
        parts = url_path.strip("/").split("/")
        if parts and parts[0] in self.languages and parts[0] != self.default_language:
            return "/" + "/".join(parts[1:]) + "/" if len(parts) > 1 else "/"
        return url_path

    def _validate_seo_tags(self) -> ValidationResult:
        """Validate canonical and hreflang tags on all pages."""
        result = ValidationResult()

        self.logger.info("\n--- Validating Canonical and Hreflang Tags ---")

        pages_checked = 0
        for url_path, lang_files in self.all_pages.items():
            for lang, file_path in lang_files.items():
                page_result = self._validate_page_seo_tags(url_path, lang, file_path)
                result.merge(page_result)
                pages_checked += 1

        self.logger.info(f"  Validated SEO tags on {pages_checked} pages")

        return result

    def _validate_page_seo_tags(
        self, url_path: str, expected_lang: str, file_path: str
    ) -> ValidationResult:
        """Validate SEO tags on a single page."""
        result = ValidationResult()

        try:
            with open(file_path, encoding="utf-8") as f:
                html_content = f.read()
        except Exception as e:
            result.add_error("SEO", f"Cannot read {file_path}: {e}")
            return result

        parser = HrefLangParser()
        try:
            parser.feed(html_content)
        except Exception as e:
            result.add_error("SEO", f"Cannot parse HTML in {file_path}: {e}")
            return result

        # Validate page language matches
        if parser.page_lang and parser.page_lang != expected_lang:
            result.add_error(
                "SEO",
                f"Page {url_path}: <html lang> is '{parser.page_lang}' but expected '{expected_lang}'",
            )

        # Validate canonical exists
        if not parser.canonical:
            result.add_error(
                "SEO", f"Page {url_path} ({expected_lang}): Missing canonical tag", file_path
            )
        else:
            # Validate canonical is self-referential
            expected_canonical = self._build_expected_url(url_path)
            if not self._urls_match(parser.canonical, expected_canonical):
                result.add_error(
                    "SEO",
                    f"Page {url_path} ({expected_lang}): Canonical URL mismatch",
                    file_path,
                    suggestion=f"Expected: {expected_canonical}, Found: {parser.canonical}",
                )
            else:
                result.add_pass()

        # Validate hreflang tags for all languages
        for lang in self.languages:
            if lang not in parser.hreflangs:
                result.add_error(
                    "SEO",
                    f"Page {url_path} ({expected_lang}): Missing hreflang for '{lang}'",
                    file_path,
                )
            else:
                # Check for URL issues (double slashes, etc.)
                href = parser.hreflangs[lang]
                if "//" in href.replace("https://", "").replace("http://", ""):
                    result.add_error(
                        "SEO",
                        f"Page {url_path} ({expected_lang}): Double slash in hreflang '{lang}': {href}",
                        file_path,
                    )
                else:
                    result.add_pass()

        # Validate x-default exists
        if not parser.x_default:
            result.add_error(
                "SEO", f"Page {url_path} ({expected_lang}): Missing hreflang x-default", file_path
            )
        else:
            # x-default should point to default language version
            if "//" in parser.x_default.replace("https://", "").replace("http://", ""):
                result.add_error(
                    "SEO",
                    f"Page {url_path} ({expected_lang}): Double slash in x-default: {parser.x_default}",
                    file_path,
                )
            else:
                result.add_pass()

        return result

    def _build_expected_url(self, url_path: str) -> str:
        """Build expected full URL from path."""
        return f"{self.site_domain}{url_path}"

    def _urls_match(self, url1: str, url2: str) -> bool:
        """Check if two URLs are equivalent (ignoring trailing slashes)."""
        u1 = url1.rstrip("/")
        u2 = url2.rstrip("/")
        return u1 == u2 or u1 + "/" == u2 or u1 == u2 + "/"

    def _validate_language_switcher(self) -> ValidationResult:
        """Validate language switcher links on all pages."""
        result = ValidationResult()

        self.logger.info("\n--- Validating Language Switcher ---")

        pages_checked = 0
        for url_path, lang_files in self.all_pages.items():
            for lang, file_path in lang_files.items():
                page_result = self._validate_page_language_switcher(url_path, lang, file_path)
                result.merge(page_result)
                pages_checked += 1

        self.logger.info(f"  Validated language switcher on {pages_checked} pages")

        return result

    def _validate_page_language_switcher(
        self, url_path: str, current_lang: str, file_path: str
    ) -> ValidationResult:
        """Validate language switcher on a single page."""
        result = ValidationResult()

        try:
            with open(file_path, encoding="utf-8") as f:
                html_content = f.read()
        except Exception as e:
            result.add_error("SWITCHER", f"Cannot read {file_path}: {e}")
            return result

        parser = HrefLangParser()
        try:
            parser.feed(html_content)
        except Exception as e:
            result.add_error("SWITCHER", f"Cannot parse {file_path}: {e}")
            return result

        # Check language switcher has links for all languages
        if len(parser.lang_switcher_links) < len(self.languages):
            result.add_warning(
                "SWITCHER",
                f"Page {url_path} ({current_lang}): Language switcher has {len(parser.lang_switcher_links)} links, expected {len(self.languages)}",
                file_path,
            )
        else:
            result.add_pass()

        # Compare language switcher links with hreflang links
        # They should be consistent (pointing to same translated pages)
        for link in parser.lang_switcher_links:
            # Check for double slashes
            if "//" in link.replace("https://", "").replace("http://", ""):
                result.add_error(
                    "SWITCHER",
                    f"Page {url_path} ({current_lang}): Double slash in language switcher link: {link}",
                    file_path,
                )

        return result

    def _validate_url_translations(self) -> ValidationResult:
        """Validate that all URL parts are properly translated."""
        result = ValidationResult()

        self.logger.info("\n--- Validating URL Translations ---")

        # Group pages by their semantic identity (same content, different language)
        # We need to match pages across languages based on hreflang tags

        pages_by_content: dict[
            str, dict[str, tuple[str, str]]
        ] = {}  # content_id -> {lang: (url, file)}

        for url_path, lang_files in self.all_pages.items():
            for lang, file_path in lang_files.items():
                try:
                    with open(file_path, encoding="utf-8") as f:
                        html_content = f.read()
                    parser = HrefLangParser()
                    parser.feed(html_content)

                    # Use x-default URL as content identifier
                    content_id = parser.x_default or url_path
                    content_id = content_id.replace(self.site_domain, "")

                    if content_id not in pages_by_content:
                        pages_by_content[content_id] = {}
                    pages_by_content[content_id][lang] = (url_path, file_path)

                except Exception:
                    pass

        # Now check URL translations for each content group
        for content_id, lang_pages in pages_by_content.items():
            if len(lang_pages) < 2:
                continue  # Skip single-language pages

            # Get URL paths for each language
            url_paths = {lang: path for lang, (path, _) in lang_pages.items()}

            # Check if paths are actually different (translated)
            unique_paths = set(url_paths.values())
            if len(unique_paths) == 1:
                # All paths identical - might be home page or intentionally same
                path = list(unique_paths)[0]
                if path != "/" and not path.startswith("/_"):
                    result.add_warning(
                        "URL_TRANS",
                        f"All languages have identical URL path: {path}",
                        suggestion="Consider translating URL slugs for SEO",
                    )
            else:
                result.add_pass()

        return result

    def _validate_default_language_prefix(self) -> ValidationResult:
        """
        Validate that default language pages don't have the language prefix in their URL.

        For example, if 'en' is the default language:
        - WRONG: /en/tags/fitness/
        - CORRECT: /tags/fitness/
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Default Language URL Prefix ---")

        pages_with_wrong_prefix = []
        for url_path in self.all_pages.keys():
            # Check if URL starts with the default language prefix
            if url_path.startswith(f"/{self.default_language}/"):
                pages_with_wrong_prefix.append(url_path)
                result.add_error(
                    "URL_PREFIX",
                    f"Default language page has language prefix in URL: {url_path}",
                    suggestion=f"Page should be at {url_path.replace(f'/{self.default_language}/', '/', 1)} (without /{self.default_language}/ prefix)",
                )
            else:
                result.add_pass()

        if pages_with_wrong_prefix:
            self.logger.info(
                f"  Found {len(pages_with_wrong_prefix)} pages with wrong language prefix"
            )
        else:
            self.logger.info(
                f"  ✓ All default language pages have correct URLs (no /{self.default_language}/ prefix)"
            )

        return result

    def _validate_hreflang_correctness(self) -> ValidationResult:
        """
        Validate that hreflang tags point to the correct translated pages (not homepage).

        For example, on a tag page /tags/fitness/:
        - hreflang="en" should point to /tags/fitness/ (not /)
        - hreflang="hr" should point to /hr/oznake/fitness/ (not /hr/)
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Hreflang Tags Point to Correct Pages ---")

        errors_found = 0
        for url_path, lang_files in self.all_pages.items():
            for lang, file_path in lang_files.items():
                try:
                    with open(file_path, encoding="utf-8") as f:
                        html_content = f.read()
                except Exception:
                    continue

                parser = HrefLangParser()
                try:
                    parser.feed(html_content)
                except Exception:
                    continue

                # Skip homepage - it's supposed to have hreflang pointing to homepage
                if url_path == "/" or url_path == f"/{lang}/":
                    result.add_pass()
                    continue

                # Check if hreflang tags point to the homepage instead of the current page
                for hreflang_lang, hreflang_url in parser.hreflangs.items():
                    # Parse the URL to get the path
                    hreflang_path = urlparse(hreflang_url).path

                    # If the hreflang path is just "/" or "/{lang}/", it's pointing to homepage
                    # when we're not on the homepage - that's wrong!
                    is_homepage_path = (
                        hreflang_path == "/"
                        or hreflang_path == f"/{hreflang_lang}/"
                        or hreflang_path == f"/{hreflang_lang}"
                    )

                    if is_homepage_path:
                        errors_found += 1
                        result.add_error(
                            "HREFLANG_INCORRECT",
                            f"Page {url_path} ({lang}): hreflang '{hreflang_lang}' points to homepage ({hreflang_path}) instead of the translated page",
                            file_path,
                            suggestion=f"Hreflang '{hreflang_lang}' should point to the {hreflang_lang} translation of this page, not the homepage",
                        )
                    else:
                        result.add_pass()

                # Also check x-default
                if parser.x_default:
                    x_default_path = urlparse(parser.x_default).path
                    is_homepage_x_default = (
                        x_default_path == "/"
                        or x_default_path == f"/{self.default_language}/"
                        or x_default_path == f"/{self.default_language}"
                    )

                    if is_homepage_x_default:
                        errors_found += 1
                        result.add_error(
                            "HREFLANG_INCORRECT",
                            f"Page {url_path} ({lang}): x-default points to homepage ({x_default_path}) instead of the default language version",
                            file_path,
                            suggestion="x-default should point to the default language version of this page, not the homepage",
                        )
                    else:
                        result.add_pass()

        if errors_found:
            self.logger.info(f"  Found {errors_found} pages with hreflang pointing to wrong pages")
        else:
            self.logger.info("  ✓ All hreflang tags point to correct pages")

        return result

    def _validate_language_switcher_same_content(self) -> ValidationResult:
        """
        Validate that language switcher links point to the same content in different languages.

        For example, on /tags/fitness/:
        - Language switcher link for 'hr' should go to /hr/oznake/fitness/ (same tag)
        - NOT to /hr/ (homepage)
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Language Switcher Points to Same Content ---")

        errors_found = 0
        for url_path, lang_files in self.all_pages.items():
            for lang, file_path in lang_files.items():
                try:
                    with open(file_path, encoding="utf-8") as f:
                        html_content = f.read()
                except Exception:
                    continue

                parser = HrefLangParser()
                try:
                    parser.feed(html_content)
                except Exception:
                    continue

                # Skip homepage - switcher should naturally point to other language homepages
                if url_path == "/" or url_path == f"/{lang}/":
                    result.add_pass()
                    continue

                # Check if language switcher links point to homepage instead of current content
                for link in parser.lang_switcher_links:
                    # Parse the link to get the path
                    link_path = link.rstrip("/") + "/" if link != "/" else "/"

                    # Determine what language this link is for based on path prefix
                    link_lang = None
                    for check_lang in self.languages:
                        if (
                            link_path.startswith(f"/{check_lang}/")
                            or link_path == f"/{check_lang}/"
                        ):
                            link_lang = check_lang
                            break

                    if link_lang is None:
                        link_lang = self.default_language

                    # If the link is just "/" or "/{lang}/", it's pointing to homepage
                    is_homepage_link = link_path == "/" or link_path == f"/{link_lang}/"

                    if is_homepage_link:
                        errors_found += 1
                        result.add_error(
                            "SWITCHER_SAME_CONTENT",
                            f"Page {url_path} ({lang}): Language switcher link '{link}' points to homepage instead of the same content in {link_lang}",
                            file_path,
                            suggestion=f"Language switcher should link to the {link_lang} translation of this page, not the homepage",
                        )
                    else:
                        result.add_pass()

        if errors_found:
            self.logger.info(f"  Found {errors_found} language switcher links pointing to homepage")
        else:
            self.logger.info("  ✓ All language switcher links point to same content")

        return result

    def _validate_internal_links(self) -> ValidationResult:
        """
        Validate that all internal links point to pages that exist.

        This catches issues like:
        - Author pages referenced but not generated (404)
        - Tag links pointing to non-existent tags
        - Any other broken internal links
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Internal Links (Broken Link Detection) ---")

        # Skip for demo projects (they have placeholder links)
        if self.is_demo_project:
            self.logger.info("  ⏭ Skipped for demo project (placeholder links expected)")
            return result

        # Build a set of all valid URLs
        valid_urls: set[str] = set()
        for url_path in self.all_pages.keys():
            # Add with and without trailing slash
            valid_urls.add(url_path)
            if url_path.endswith("/"):
                valid_urls.add(url_path.rstrip("/"))
            else:
                valid_urls.add(url_path + "/")

        # Track broken links (to avoid duplicate errors)
        broken_links: dict[str, set[str]] = {}  # broken_url -> set of source pages

        for url_path, lang_files in self.all_pages.items():
            for lang, file_path in lang_files.items():
                try:
                    with open(file_path, encoding="utf-8") as f:
                        html_content = f.read()
                except Exception:
                    continue

                parser = HrefLangParser()
                try:
                    parser.feed(html_content)
                except Exception:
                    continue

                for link in parser.internal_links:
                    # Normalize the link
                    link_path = link.split("?")[0].split("#")[0]  # Remove query and fragment
                    if not link_path.endswith("/"):
                        link_path += "/"

                    # Skip static asset paths
                    if (
                        link_path.startswith("/_")
                        or link_path.startswith("/favicon")
                        or link_path.startswith("/images")
                    ):
                        continue

                    # Check if the link target exists
                    if link_path not in valid_urls and link_path.rstrip("/") not in valid_urls:
                        if link_path not in broken_links:
                            broken_links[link_path] = set()
                        broken_links[link_path].add(url_path)

        # Report broken links
        if broken_links:
            for broken_url, source_pages in sorted(broken_links.items()):
                # Determine what type of page is missing
                page_type = "page"
                if "/author/" in broken_url or "/autor/" in broken_url:
                    page_type = "author page"
                elif "/tags/" in broken_url or "/oznake/" in broken_url:
                    page_type = "tag page"

                result.add_error(
                    "BROKEN_LINK",
                    f"Broken internal link: {broken_url} ({page_type} not found)",
                    suggestion=f"Referenced from: {', '.join(sorted(source_pages)[:3])}{'...' if len(source_pages) > 3 else ''}",
                )

            self.logger.info(f"  Found {len(broken_links)} broken internal links")
        else:
            self.logger.info("  ✓ All internal links point to existing pages")
            result.add_pass()

        return result

    def _validate_empty_sections(self) -> ValidationResult:
        """
        Validate that sections have content (no empty grids/layouts).

        Detects cases where section containers render but the content inside is empty
        (e.g., team-layout with no team cards, pricing-grid with no pricing cards).
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Section Content ---")

        # Patterns that indicate empty content containers
        empty_content_patterns = [
            # Grid/layout containers that should have children
            (
                r'<div class="[^"]*(?:grid|layout|list|items|cards)[^"]*">\s*</div>',
                "empty grid/layout",
            ),
            (r"<ul[^>]*>\s*</ul>", "empty list"),
            (r"<ol[^>]*>\s*</ol>", "empty ordered list"),
            # Specific component patterns
            (r'<div class="team-layout">\s*</div>', "empty team section"),
            (r'<div class="testimonial-list">\s*</div>', "empty testimonials"),
            (r'<div class="pricing-grid">\s*</div>', "empty pricing grid"),
            (r'<div class="feature-grid-layout">\s*</div>', "empty feature grid"),
            (r'<div class="faq-layout">\s*</div>', "empty FAQ"),
            (r'<div class="stats-grid">\s*</div>', "empty stats grid"),
            (r'<div class="contact-info-list">\s*</div>', "empty contact info"),
            (r'<div class="gallery-grid">\s*</div>', "empty gallery"),
            (r'<div class="timeline-items">\s*</div>', "empty timeline"),
            (r'<div class="logo-grid">\s*</div>', "empty logo cloud"),
        ]

        empty_sections_found = 0

        for url_path, langs_data in self.all_pages.items():
            for lang, file_path in langs_data.items():
                try:
                    with open(file_path, encoding="utf-8") as f:
                        content = f.read()

                    for pattern, issue_type in empty_content_patterns:
                        matches = list(re.finditer(pattern, content, re.IGNORECASE | re.DOTALL))
                        for match in matches:
                            # Look backwards for the nearest section with an id
                            before_match = content[: match.start()]
                            section_match = re.search(
                                r'<section[^>]*id="([^"]+)"[^>]*>',
                                before_match[-2000:] if len(before_match) > 2000 else before_match,
                            )
                            section_id = section_match.group(1) if section_match else "unknown"

                            result.add_error(
                                "EMPTY_SECTION",
                                f"Page {url_path} ({lang}): Section '{section_id}' has {issue_type}",
                                suggestion="Check config uses correct property names (e.g., 'tiers' not 'plans', 'team_members' not 'members')",
                            )
                            empty_sections_found += 1

                except Exception as e:
                    result.add_warning("OUTPUT", f"Could not check {file_path}: {e}")

        if empty_sections_found > 0:
            self.logger.info(f"  Found {empty_sections_found} empty section(s)")
        else:
            self.logger.info("  ✓ All sections have content")
            result.add_pass()

        return result

    def _validate_breadcrumb_language(self) -> ValidationResult:
        """
        Validate that breadcrumb labels and URLs match the page language.

        Detects cases where:
        - English labels appear on non-English pages (e.g., "Authors" on Croatian page)
        - Wrong language URL prefixes in breadcrumb links (e.g., "/author/" on Croatian page)

        This validation is language-agnostic and checks for common mismatches.
        """
        result = ValidationResult()

        self.logger.info("\n--- Validating Breadcrumb Language Consistency ---")

        # English labels that should be translated (excluding internationalized words)
        # Note: Words like Blog, FAQ, Portfolio are often kept in English internationally
        english_labels = {
            "Home",
            "Authors",
            "Services",
            "Pricing",
            "Contact",
            "About",
            "Tags",
            "Category",
            "Store",
            "Shop",
            "Products",
            "Events",
            "Courses",
            "Careers",
            "Tools",
        }

        # URL slug patterns that indicate English (for non-default-English sites)
        english_url_patterns = [
            "/author/",
            "/authors/",
            "/tags/",
            "/blog/",
            "/services/",
            "/portfolio/",
            "/pricing/",
            "/contact/",
            "/faq/",
            "/about/",
            "/shop/",
            "/store/",
            "/products/",
            "/events/",
            "/courses/",
            "/careers/",
            "/tools/",
        ]

        breadcrumb_issues = 0

        for url_path, langs_data in self.all_pages.items():
            for lang, file_path in langs_data.items():
                # Skip English pages (they should have English labels)
                if lang == "en":
                    result.add_pass()
                    continue

                try:
                    with open(file_path, encoding="utf-8") as f:
                        content = f.read()

                    # Find breadcrumb sections
                    breadcrumb_match = re.search(
                        r'<(?:nav|div|ol)[^>]*class="[^"]*breadcrumb[^"]*"[^>]*>(.*?)</(?:nav|div|ol)>',
                        content,
                        re.IGNORECASE | re.DOTALL,
                    )

                    if breadcrumb_match:
                        breadcrumb_html = breadcrumb_match.group(1)

                        # Check for English labels in non-English pages
                        for label in english_labels:
                            # Match the label as a standalone word (not part of another word)
                            pattern = rf">\s*{re.escape(label)}\s*<"
                            if re.search(pattern, breadcrumb_html, re.IGNORECASE):
                                result.add_error(
                                    "BREADCRUMB_LANG",
                                    f"Page {url_path} ({lang}): Breadcrumb has English label '{label}'",
                                    file_path,
                                    suggestion=f"Translate breadcrumb label to {lang}",
                                )
                                breadcrumb_issues += 1

                        # Check for English URL patterns in non-English breadcrumb links
                        # Only flag if the page language is not the default AND the URL prefix doesn't match the language
                        for pattern in english_url_patterns:
                            if pattern in breadcrumb_html:
                                # Check if the link is for a different language version (which would be wrong)
                                # Links like href="/author/..." on a Croatian page are wrong
                                # unless it's a hreflang/alternate link
                                if (
                                    f'href="{pattern}' in breadcrumb_html
                                    or f"href='{pattern}" in breadcrumb_html
                                ):
                                    # This could be valid if it's an absolute path to an English page
                                    # Only flag if the page itself is not English
                                    if lang != self.default_language and "en" not in url_path:
                                        result.add_error(
                                            "BREADCRUMB_URL",
                                            f"Page {url_path} ({lang}): Breadcrumb link uses English URL pattern '{pattern}'",
                                            file_path,
                                            suggestion=f"Use translated URL slug for {lang} language",
                                        )
                                        breadcrumb_issues += 1

                except Exception as e:
                    result.add_warning("OUTPUT", f"Could not check breadcrumbs in {file_path}: {e}")

        if breadcrumb_issues > 0:
            self.logger.info(f"  Found {breadcrumb_issues} breadcrumb language issue(s)")
        else:
            self.logger.info("  ✓ All breadcrumb labels match page language")
            result.add_pass()

        return result
