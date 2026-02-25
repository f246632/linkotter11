"""Tests for reference validation rules."""

from src_py.precompiler.rules.base import CATEGORY_REFERENCES, SEVERITY_ERROR
from src_py.precompiler.rules.references import MissingReferenceRule


class TestMissingReferenceRule:
    """Test MissingReferenceRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = MissingReferenceRule()

        assert rule.rule_id == "REF001"
        assert rule.category == CATEGORY_REFERENCES
        assert rule.description == "Detect references to non-existent items"

    def test_no_issues_when_no_collections(self) -> None:
        """Test rule returns no issues for site without collections."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "title": "Home"}},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_references_exist(self) -> None:
        """Test no issues when all references exist."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {
                "blog": {"collection_type": "blog"},
                "author-john": {"page_id": "author-john"},
            },
            "collection_items": {"blog": [{"item_id": "post-1", "author": "author-john"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_missing_author_reference(self) -> None:
        """Test detection of missing author reference."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {"blog": [{"item_id": "post-1", "author": "missing-author"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_REFERENCES
        assert issue.rule_id == "REF001"
        assert "missing-author" in issue.message
        assert issue.affected_file == "pages/blog-colllection/post-1.yaml"
        assert issue.field_path == "author"
        assert "authors-colllection" in issue.proposed_fix

    def test_detects_missing_category_reference(self) -> None:
        """Test detection of missing category reference."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {
                "blog": [{"item_id": "post-1", "category": "non-existent-category"}]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "non-existent-category" in issue.message
        assert issue.field_path == "category"

    def test_handles_list_of_references(self) -> None:
        """Test handling of multiple references (e.g., tags)."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {
                "blog": {"collection_type": "blog"},
                "tag-seo": {"page_id": "tag-seo"},
            },
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "tags": ["tag-seo", "tag-missing", "tag-also-missing"],
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        # Should find 2 missing tags (tag-seo exists)
        assert len(issues) == 2

        missing_tags = [issue.message for issue in issues]
        assert any("tag-missing" in msg for msg in missing_tags)
        assert any("tag-also-missing" in msg for msg in missing_tags)

    def test_universal_collection_handling(self) -> None:
        """Test rule works with ANY collection type (not just 'blog')."""
        rule = MissingReferenceRule()

        # Test with non-English collection name
        config_data = {
            "pages": {"vijesti": {"collection_type": "vijesti"}},  # Croatian for "news"
            "collection_items": {"vijesti": [{"item_id": "clanak-1", "author": "missing-autor"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "missing-autor" in issues[0].message
        assert "vijesti-colllection" in issues[0].affected_file

    def test_multiple_collections_with_issues(self) -> None:
        """Test detection across multiple collections."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {
                "blog": {"collection_type": "blog"},
                "portfolio": {"collection_type": "portfolio"},
            },
            "collection_items": {
                "blog": [{"item_id": "post-1", "author": "missing-blog-author"}],
                "portfolio": [{"item_id": "project-1", "author": "missing-portfolio-author"}],
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        # Verify both collections were checked
        files = [issue.affected_file for issue in issues]
        assert any("blog-colllection" in f for f in files)
        assert any("portfolio-colllection" in f for f in files)

    def test_ignores_non_string_references(self) -> None:
        """Test rule handles non-string reference values gracefully."""
        rule = MissingReferenceRule()

        config_data = {
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "author": {"name": "John Doe"},  # Object, not reference
                        "tags": [123, 456],  # Numbers, not strings
                    }
                ]
            },
        }

        # Should not raise errors, just skip non-string values
        issues = rule.check(config_data)
        assert len(issues) == 0
