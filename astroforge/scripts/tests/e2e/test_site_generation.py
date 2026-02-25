#!/usr/bin/env python3
"""
End-to-End Tests for Site Generation

Tests the complete site generation workflow including:
- Config loading and validation
- Template rendering
- JSON-LD generation
- Output file creation
"""

import json
import sys
from html.parser import HTMLParser
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

import unittest

import yaml

# ANSI colors
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


class JsonLdExtractor(HTMLParser):
    """Extract JSON-LD from HTML."""

    def __init__(self):
        super().__init__()
        self.json_ld_blocks = []
        self.in_json_ld = False
        self.current_content = ""

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "script" and attrs_dict.get("type") == "application/ld+json":
            self.in_json_ld = True
            self.current_content = ""

    def handle_endtag(self, tag):
        if tag == "script" and self.in_json_ld:
            self.in_json_ld = False
            if self.current_content.strip():
                try:
                    data = json.loads(self.current_content.strip())
                    self.json_ld_blocks.append(data)
                except json.JSONDecodeError:
                    pass

    def handle_data(self, data):
        if self.in_json_ld:
            self.current_content += data


class TestSiteGenerationOutput(unittest.TestCase):
    """Test that generated sites have correct structure."""

    @classmethod
    def setUpClass(cls):
        """Set up class-level fixtures."""
        cls.project_root = Path(__file__).parent.parent.parent.parent
        cls.output_dir = cls.project_root / "output"

    def test_output_directory_exists(self):
        """Test that output directory exists."""
        self.assertTrue(self.output_dir.exists(), "Output directory should exist")

    def test_ai_test_output_exists(self):
        """Test that ai_test output exists."""
        ai_test_dir = self.output_dir / "ai_test"
        if ai_test_dir.exists():
            self.assertTrue(ai_test_dir.is_dir())
        else:
            self.skipTest("ai_test output not generated")

    def test_generated_pages_have_html(self):
        """Test that generated pages are valid HTML files."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            html_files = list(project_dir.rglob("*.html"))
            self.assertGreater(
                len(html_files), 0, f"Project {project_dir.name} should have HTML files"
            )

            for html_file in html_files:
                with open(html_file, encoding="utf-8") as f:
                    content = f.read()
                # Check for doctype in case-insensitive manner
                self.assertTrue(
                    "<!doctype html>" in content.lower(), f"{html_file} should be valid HTML"
                )


class TestJsonLdInGeneratedPages(unittest.TestCase):
    """Test JSON-LD in generated pages."""

    @classmethod
    def setUpClass(cls):
        """Set up class-level fixtures."""
        cls.project_root = Path(__file__).parent.parent.parent.parent
        cls.output_dir = cls.project_root / "output"

    def _extract_jsonld_from_file(self, html_file: Path):
        """Extract JSON-LD from an HTML file."""
        with open(html_file, encoding="utf-8") as f:
            content = f.read()

        parser = JsonLdExtractor()
        parser.feed(content)
        return parser.json_ld_blocks

    def test_homepage_has_organization_schema(self):
        """Test that homepages have Organization schema."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            homepage = project_dir / "index.html"
            if not homepage.exists():
                continue

            jsonld_blocks = self._extract_jsonld_from_file(homepage)
            all_types = set()

            for block in jsonld_blocks:
                if isinstance(block, list):
                    for item in block:
                        if "@type" in item:
                            all_types.add(item["@type"])
                elif isinstance(block, dict) and "@type" in block:
                    all_types.add(block["@type"])

            self.assertIn(
                "Organization",
                all_types,
                f"Homepage of {project_dir.name} should have Organization schema",
            )

    def test_homepage_has_website_schema(self):
        """Test that homepages have WebSite schema."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            homepage = project_dir / "index.html"
            if not homepage.exists():
                continue

            jsonld_blocks = self._extract_jsonld_from_file(homepage)
            all_types = set()

            for block in jsonld_blocks:
                if isinstance(block, list):
                    for item in block:
                        if "@type" in item:
                            all_types.add(item["@type"])
                elif isinstance(block, dict) and "@type" in block:
                    all_types.add(block["@type"])

            self.assertIn(
                "WebSite", all_types, f"Homepage of {project_dir.name} should have WebSite schema"
            )

    def test_non_homepage_has_breadcrumbs(self):
        """Test that non-homepage pages have BreadcrumbList schema."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            # Find a non-homepage page
            for html_file in project_dir.rglob("*.html"):
                if html_file.name == "index.html" and html_file.parent == project_dir:
                    continue  # Skip homepage
                if "de" in str(html_file) and html_file.parent.name == "de":
                    continue  # Skip non-default language homepage

                jsonld_blocks = self._extract_jsonld_from_file(html_file)
                all_types = set()

                for block in jsonld_blocks:
                    if isinstance(block, list):
                        for item in block:
                            if "@type" in item:
                                all_types.add(item["@type"])
                    elif isinstance(block, dict) and "@type" in block:
                        all_types.add(block["@type"])

                if all_types:  # Only check pages with JSON-LD
                    self.assertIn(
                        "BreadcrumbList",
                        all_types,
                        f"Page {html_file} should have BreadcrumbList schema",
                    )
                    break  # Only test one page per project

    def test_jsonld_has_valid_context(self):
        """Test that all JSON-LD has valid @context."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            for html_file in list(project_dir.rglob("*.html"))[:5]:  # Test first 5 pages
                jsonld_blocks = self._extract_jsonld_from_file(html_file)

                for block in jsonld_blocks:
                    if isinstance(block, list):
                        for item in block:
                            if isinstance(item, dict):
                                self.assertEqual(
                                    item.get("@context"),
                                    "https://schema.org",
                                    f"Invalid @context in {html_file}",
                                )
                    elif isinstance(block, dict):
                        self.assertEqual(
                            block.get("@context"),
                            "https://schema.org",
                            f"Invalid @context in {html_file}",
                        )

    def test_jsonld_entities_have_ids(self):
        """Test that top-level JSON-LD entities have @id."""
        required_id_types = {"Organization", "WebSite", "WebPage", "BreadcrumbList"}

        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            for html_file in list(project_dir.rglob("*.html"))[:5]:
                jsonld_blocks = self._extract_jsonld_from_file(html_file)

                for block in jsonld_blocks:
                    items = block if isinstance(block, list) else [block]

                    for item in items:
                        if not isinstance(item, dict):
                            continue

                        item_type = item.get("@type")
                        if item_type in required_id_types:
                            self.assertIn(
                                "@id", item, f"{item_type} in {html_file} should have @id"
                            )


class TestCanonicalAndHreflang(unittest.TestCase):
    """Test canonical URLs and hreflang tags."""

    @classmethod
    def setUpClass(cls):
        """Set up class-level fixtures."""
        cls.project_root = Path(__file__).parent.parent.parent.parent
        cls.output_dir = cls.project_root / "output"

    def test_pages_have_canonical_url(self):
        """Test that pages have canonical URL."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            for html_file in list(project_dir.rglob("*.html"))[:5]:
                with open(html_file, encoding="utf-8") as f:
                    content = f.read()

                self.assertIn(
                    'rel="canonical"', content, f"Page {html_file} should have canonical URL"
                )

    def test_multilingual_pages_have_hreflang(self):
        """Test that multilingual sites have hreflang tags."""
        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            # Check if this is a multilingual site
            has_lang_dirs = any(d.is_dir() and len(d.name) == 2 for d in project_dir.iterdir())

            if has_lang_dirs:
                homepage = project_dir / "index.html"
                if homepage.exists():
                    with open(homepage, encoding="utf-8") as f:
                        content = f.read()

                    self.assertIn(
                        "hreflang=",
                        content,
                        f"Multilingual site {project_dir.name} should have hreflang tags",
                    )


class TestLinkIntegrity(unittest.TestCase):
    """Test that links are valid and not broken."""

    @classmethod
    def setUpClass(cls):
        """Set up class-level fixtures."""
        cls.project_root = Path(__file__).parent.parent.parent.parent
        cls.output_dir = cls.project_root / "output"

    def test_no_hash_only_category_links(self):
        """Test that blog category links don't use '#' placeholder."""
        import re

        hash_link_pattern = re.compile(r'href="#"[^>]*class="[^"]*blog-category[^"]*"')

        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            for html_file in project_dir.rglob("*.html"):
                with open(html_file, encoding="utf-8") as f:
                    content = f.read()

                matches = hash_link_pattern.findall(content)
                self.assertEqual(
                    len(matches),
                    0,
                    f"Page {html_file} has broken category links using '#': {matches}",
                )

    def test_blog_categories_are_linked(self):
        """Test that blog post categories at top of posts are clickable links."""
        import re

        # Check for category as span (not linked) vs category as link
        unlinked_category = re.compile(r'<span[^>]*class="[^"]*blog-post-category[^"]*">')

        for project_dir in self.output_dir.iterdir():
            if not project_dir.is_dir():
                continue

            # Find blog posts (pages with /blog/ in path that aren't listing pages)
            blog_posts = []
            for html_file in project_dir.rglob("*.html"):
                path_str = str(html_file)
                if "/blog/" in path_str and html_file.name == "index.html":
                    # Check if this is a post (has more depth than just /blog/)
                    rel_path = html_file.relative_to(project_dir)
                    parts = rel_path.parts
                    if len(parts) > 2:  # blog/category/slug/index.html
                        blog_posts.append(html_file)

            for html_file in blog_posts[:3]:  # Check first 3 posts
                with open(html_file, encoding="utf-8") as f:
                    content = f.read()

                # Skip if no categories section
                if "blog-post-categories" not in content:
                    continue

                # Check if categories are links, not spans
                matches = unlinked_category.findall(content)
                self.assertEqual(
                    len(matches),
                    0,
                    f"Blog post {html_file} has unlinked category (should be <a>, not <span>)",
                )


class TestConfigValidation(unittest.TestCase):
    """Test that config files are valid."""

    @classmethod
    def setUpClass(cls):
        """Set up class-level fixtures."""
        cls.project_root = Path(__file__).parent.parent.parent.parent
        cls.config_dir = cls.project_root / "config"

    def test_site_configs_are_valid_yaml(self):
        """Test that site_config.yaml files are valid YAML."""
        for config_project in self.config_dir.iterdir():
            if not config_project.is_dir():
                continue

            site_config = config_project / "site_config.yaml"
            if site_config.exists():
                with open(site_config) as f:
                    try:
                        data = yaml.safe_load(f)
                        self.assertIsNotNone(data, f"{site_config} should not be empty")
                    except yaml.YAMLError as e:
                        self.fail(f"{site_config} is not valid YAML: {e}")

    def test_page_configs_are_valid_yaml(self):
        """Test that page config files are valid YAML."""
        for config_project in self.config_dir.iterdir():
            if not config_project.is_dir():
                continue

            pages_dir = config_project / "pages"
            if pages_dir.exists():
                for page_file in pages_dir.glob("*.yaml"):
                    with open(page_file) as f:
                        try:
                            data = yaml.safe_load(f)
                            self.assertIsNotNone(data, f"{page_file} should not be empty")
                        except yaml.YAMLError as e:
                            self.fail(f"{page_file} is not valid YAML: {e}")

    def test_collection_configs_have_required_fields(self):
        """Test that collection configs have required fields."""
        for config_project in self.config_dir.iterdir():
            if not config_project.is_dir():
                continue

            collections_dir = config_project / "collections"
            if collections_dir.exists():
                for collection_dir in collections_dir.iterdir():
                    if not collection_dir.is_dir():
                        continue

                    collection_yaml = collection_dir / "_collection.yaml"
                    if collection_yaml.exists():
                        with open(collection_yaml) as f:
                            data = yaml.safe_load(f)

                        self.assertIn(
                            "collection_type",
                            data,
                            f"{collection_yaml} should have collection_type",
                        )


def main():
    """Run tests with custom output."""
    print("\n" + "=" * 60)
    print("  End-to-End Tests: Site Generation")
    print("=" * 60 + "\n")

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestSiteGenerationOutput))
    suite.addTests(loader.loadTestsFromTestCase(TestJsonLdInGeneratedPages))
    suite.addTests(loader.loadTestsFromTestCase(TestCanonicalAndHreflang))
    suite.addTests(loader.loadTestsFromTestCase(TestLinkIntegrity))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigValidation))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print(f"  {GREEN}✓ All E2E tests passed{RESET}")
    else:
        print(f"  {RED}✗ Some tests failed{RESET}")
    print("=" * 60 + "\n")

    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
