"""Tests for SEO validation rules."""


from src_py.precompiler.rules.base import CATEGORY_SEO, SEVERITY_ERROR, SEVERITY_WARNING
from src_py.precompiler.rules.seo import (
    VALID_SCHEMA_TYPES,
    InvalidSchemaTypeRule,
    MissingSEOFieldsRule,
    SEOFieldLengthRule,
    SlugConflictRule,
)


class TestMissingSEOFieldsRule:
    """Test MissingSEOFieldsRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = MissingSEOFieldsRule()

        assert rule.rule_id == "SEO001"
        assert rule.category == CATEGORY_SEO
        assert rule.description == "Detect missing critical SEO fields"

    def test_no_issues_when_all_fields_present(self) -> None:
        """Test no issues when all SEO fields present."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": {"en": "home"},
                    "title": {"en": "Home Page"},
                    "meta_title": {"en": "Home | My Site"},
                    "meta_description": {"en": "Welcome to my site"},
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_missing_slug(self) -> None:
        """Test detection of missing slug field."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "about": {
                    "page_id": "about",
                    "title": {"en": "About"},
                    "meta_description": {"en": "About us"},
                    # slug missing!
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_SEO
        assert issue.rule_id == "SEO001"
        assert "slug" in issue.message
        assert issue.affected_file == "pages/about.yaml"
        assert issue.field_path == "slug"
        assert "slug" in issue.proposed_fix.lower()

    def test_detects_missing_meta_description(self) -> None:
        """Test detection of missing meta_description."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "services": {
                    "page_id": "services",
                    "slug": {"en": "services"},
                    "title": {"en": "Services"},
                    # meta_description missing!
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "meta_description" in issue.message
        assert issue.field_path == "meta_description"

    def test_detects_missing_title_and_meta_title(self) -> None:
        """Test detection when both title and meta_title missing."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "contact": {
                    "page_id": "contact",
                    "slug": {"en": "contact"},
                    "meta_description": {"en": "Contact us"},
                    # Both title and meta_title missing!
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Should detect meta_description for missing and missing title
        assert any("title" in issue.message for issue in issues)

    def test_accepts_title_as_meta_title_fallback(self) -> None:
        """Test that title can substitute for meta_title."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": {"en": "home"},
                    "title": {"en": "Home Page"},  # Should work as fallback
                    "meta_description": {"en": "Welcome"},
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Should not complain about missing meta_title
        assert not any("meta_title" in issue.message for issue in issues)

    def test_detects_missing_slug_in_collection_items(self) -> None:
        """Test detection of missing slug in collection items."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "blog": {
                    "collection_type": "blog",
                    "slug": {"en": "blog"},
                    "title": {"en": "Blog"},
                    "meta_description": {"en": "Our blog posts"},
                }
            },
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "title": {"en": "My Post"},
                        # slug missing!
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert "slug" in issue.message
        assert "post-1" in issue.message
        assert issue.affected_file == "pages/blog-colllection/post-1.yaml"

    def test_handles_empty_slug_values(self) -> None:
        """Test detection when slug is empty string."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",  # Empty string
                    "title": {"en": "Home"},
                    "meta_description": {"en": "Welcome"},
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "slug" in issues[0].message

    def test_multiple_pages_with_issues(self) -> None:
        """Test detection across multiple pages."""
        rule = MissingSEOFieldsRule()

        config_data = {
            "pages": {
                "page1": {
                    "page_id": "page1",
                    "title": {"en": "Page 1"},
                    # missing slug and meta_description
                },
                "page2": {
                    "page_id": "page2",
                    "slug": {"en": "page2"},
                    # missing meta_description and title
                },
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) >= 2

        # Verify both pages reported
        affected_files = [issue.affected_file for issue in issues]
        assert "pages/page1.yaml" in affected_files
        assert "pages/page2.yaml" in affected_files


class TestSEOFieldLengthRule:
    """Test SEOFieldLengthRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = SEOFieldLengthRule()

        assert rule.rule_id == "SEO002"
        assert rule.category == CATEGORY_SEO
        assert rule.description == "Validate SEO field length constraints"

    def test_no_issues_when_lengths_optimal(self) -> None:
        """Test no issues when field lengths are optimal."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_title": {"en": "A" * 55},  # Optimal length
                    "meta_description": {"en": "A" * 155},  # Optimal length
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_meta_title_too_short(self) -> None:
        """Test detection of too-short meta_title."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_title": {"en": "Short"},  # Too short
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert "too short" in issue.message
        assert "meta_title" in issue.message
        assert issue.field_path == "meta_title.en"

    def test_detects_meta_title_too_long(self) -> None:
        """Test detection of too-long meta_title."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_title": {"en": "A" * 100},  # Too long
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert "too long" in issue.message
        assert "meta_title" in issue.message

    def test_detects_meta_description_too_short(self) -> None:
        """Test detection of too-short meta_description."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_description": {"en": "Too short"},
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "too short" in issue.message
        assert "meta_description" in issue.message

    def test_detects_meta_description_too_long(self) -> None:
        """Test detection of too-long meta_description."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_description": {"en": "A" * 200},  # Too long
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "too long" in issue.message
        assert "meta_description" in issue.message

    def test_checks_multiple_languages(self) -> None:
        """Test checking across multiple languages."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_title": {
                        "en": "Short",  # Too short
                        "hr": "A" * 100,  # Too long
                    },
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        # One issue for each language
        languages_in_issues = [issue.field_path.split(".")[-1] for issue in issues]
        assert "en" in languages_in_issues
        assert "hr" in languages_in_issues

    def test_uses_title_as_meta_title_fallback(self) -> None:
        """Test that title is checked if meta_title not present."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "title": {"en": "Short"},  # Too short
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "too short" in issues[0].message

    def test_handles_non_multilingual_fields(self) -> None:
        """Test handling of non-multilingual field values."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_title": "Short",  # String, not dict
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "too short" in issues[0].message

    def test_skips_pages_without_fields(self) -> None:
        """Test rule skips pages without meta fields."""
        rule = SEOFieldLengthRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    # No meta fields
                }
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 0


class TestInvalidSchemaTypeRule:
    """Test InvalidSchemaTypeRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = InvalidSchemaTypeRule()

        assert rule.rule_id == "SEO003"
        assert rule.category == CATEGORY_SEO
        assert rule.description == "Validate Schema.org type references"

    def test_no_issues_when_valid_schema_types(self) -> None:
        """Test no issues when using valid Schema.org types."""
        rule = InvalidSchemaTypeRule()

        config_data = {
            "pages": {
                "blog": {"page_id": "blog", "schema_type": "BlogPosting"},
                "about": {"page_id": "about", "schema_type": "WebPage"},
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_invalid_schema_type_in_page(self) -> None:
        """Test detection of invalid schema type in regular page."""
        rule = InvalidSchemaTypeRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "schema_type": "InvalidSchemaType",  # Not valid
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_SEO
        assert issue.rule_id == "SEO003"
        assert "InvalidSchemaType" in issue.message
        assert issue.affected_file == "pages/home.yaml"
        assert issue.field_path == "schema_type"

    def test_detects_invalid_schema_type_in_collection_item(self) -> None:
        """Test detection of invalid schema type in collection item."""
        rule = InvalidSchemaTypeRule()

        config_data = {
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "schema_type": "FakeType",  # Invalid
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "FakeType" in issue.message
        assert "post-1" in issue.message
        assert issue.affected_file == "pages/blog-colllection/post-1.yaml"

    def test_all_documented_types_are_valid(self) -> None:
        """Test that all types from schema_rich are valid."""
        common_types = [
            "WebPage",
            "BlogPosting",
            "Article",
            "Course",
            "Event",
            "Recipe",
            "JobPosting",
            "Book",
            "SoftwareApplication",
        ]

        for schema_type in common_types:
            assert schema_type in VALID_SCHEMA_TYPES, f"{schema_type} should be valid"

    def test_skips_pages_without_schema_type(self) -> None:
        """Test rule skips pages without schema_type field."""
        rule = InvalidSchemaTypeRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    # No schema_type
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_multiple_invalid_types(self) -> None:
        """Test detection of multiple invalid types."""
        rule = InvalidSchemaTypeRule()

        config_data = {
            "pages": {
                "page1": {"page_id": "page1", "schema_type": "Invalid1"},
                "page2": {"page_id": "page2", "schema_type": "Invalid2"},
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        invalid_types = [issue.message for issue in issues]
        assert any("Invalid1" in msg for msg in invalid_types)
        assert any("Invalid2" in msg for msg in invalid_types)


class TestSlugConflictRule:
    """Test SlugConflictRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = SlugConflictRule()

        assert rule.rule_id == "SEO004"
        assert rule.category == CATEGORY_SEO
        assert rule.description == "Detect L1 URL slug conflicts (ADR-005)"

    def test_no_issues_when_all_slugs_unique(self) -> None:
        """Test no issues when all slugs are unique."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "about": {"slug": {"en": "about"}},
                "services": {"slug": {"en": "services"}},
                "blog": {"collection_type": "blog", "slug": {"en": "blog"}},
            },
            "collection_items": {
                "blog": [
                    {"item_id": "post-1", "slug": {"en": "my-post"}},
                    {"item_id": "post-2", "slug": {"en": "another-post"}},
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_conflict_between_pages(self) -> None:
        """Test detection of conflict between two regular pages."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "about": {"slug": {"en": "same-slug"}},
                "services": {"slug": {"en": "same-slug"}},  # Conflict!
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_SEO
        assert issue.rule_id == "SEO004"
        assert "conflict" in issue.message.lower()
        assert "same-slug" in issue.message
        assert issue.field_path == "slug"

    def test_detects_conflict_between_page_and_collection_item(self) -> None:
        """Test detection of conflict between page and collection item."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "about": {"slug": {"en": "about"}},
                "blog": {"collection_type": "blog"},
            },
            "collection_items": {
                "blog": [
                    {"item_id": "post-1", "slug": {"en": "about"}},  # Conflict with page!
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "about" in issue.message
        assert "conflict" in issue.message.lower()

    def test_detects_conflict_between_collection_items(self) -> None:
        """Test detection of conflict between two collection items."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {"item_id": "post-1", "slug": {"en": "duplicate"}},
                    {"item_id": "post-2", "slug": {"en": "duplicate"}},  # Conflict!
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "duplicate" in issues[0].message

    def test_detects_conflict_with_category_slug(self) -> None:
        """Test detection of conflict with category archive slug."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "about": {"slug": {"en": "seo"}},  # Conflicts with category!
                "blog": {
                    "collection_type": "blog",
                    "categories": [{"id": "seo", "slug": {"en": "seo"}}],
                },
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "seo" in issues[0].message
        assert "conflict" in issues[0].message.lower()

    def test_checks_multiple_languages_independently(self) -> None:
        """Test that conflicts are checked per-language."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "about": {"slug": {"en": "about", "hr": "o-nama"}},
                "services": {"slug": {"en": "services", "hr": "o-nama"}},  # Conflict in hr only
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "[hr]" in issue.message
        assert "o-nama" in issue.message

    def test_handles_non_multilingual_slugs(self) -> None:
        """Test handling of non-multilingual slug values."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "about": {"slug": "same"},  # String, not dict
                "services": {"slug": "same"},  # Conflict in all languages
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Should detect conflict in both languages
        assert len(issues) >= 1

    def test_adr_005_url_flattening_all_at_l1(self) -> None:
        """Test ADR-005: All items/categories/pages compete at L1."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "about": {"slug": {"en": "learn"}},
                "blog": {
                    "collection_type": "blog",
                    "slug": {"en": "blog"},
                    "categories": [{"id": "education", "slug": {"en": "learn"}}],  # Conflict!
                },
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        # Should mention both page and category
        assert "learn" in issues[0].message

    def test_proposed_fix_mentions_adr_005(self) -> None:
        """Test that proposed fix references ADR-005."""
        rule = SlugConflictRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "page1": {"slug": {"en": "conflict"}},
                "page2": {"slug": {"en": "conflict"}},
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "ADR-005" in issues[0].proposed_fix or "ADR-005" in issues[0].message
