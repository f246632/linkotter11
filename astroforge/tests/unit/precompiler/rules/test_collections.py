"""Tests for collection validation rules."""

from src_py.precompiler.rules.base import (
    CATEGORY_COLLECTIONS,
    SEVERITY_ERROR,
    SEVERITY_WARNING,
)
from src_py.precompiler.rules.collections import (
    CategoryWithoutCollectionRule,
    EmptyCollectionRule,
    OrphanCollectionItemRule,
)


class TestEmptyCollectionRule:
    """Test EmptyCollectionRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = EmptyCollectionRule()

        assert rule.rule_id == "COLL001"
        assert rule.category == CATEGORY_COLLECTIONS
        assert rule.description == "Detect collection pages with no items"

    def test_no_issues_when_no_collections(self) -> None:
        """Test rule returns no issues for site without collections."""
        rule = EmptyCollectionRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "title": "Home"}},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_collection_has_items(self) -> None:
        """Test no issues when collection has items."""
        rule = EmptyCollectionRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {"blog": [{"item_id": "post-1"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_empty_collection(self) -> None:
        """Test detection of empty collection."""
        rule = EmptyCollectionRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {"blog": []},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert issue.category == CATEGORY_COLLECTIONS
        assert issue.rule_id == "COLL001"
        assert "blog" in issue.message
        assert "no items" in issue.message.lower()
        assert issue.affected_file == "pages/blog.yaml"
        assert "blog-colllection" in issue.proposed_fix

    def test_detects_collection_without_items_key(self) -> None:
        """Test detection when collection_items doesn't include the collection."""
        rule = EmptyCollectionRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {},  # No entry for blog
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "blog" in issues[0].message

    def test_universal_collection_handling(self) -> None:
        """Test rule works with ANY collection type."""
        rule = EmptyCollectionRule()

        # Test with non-English collection name
        config_data = {
            "pages": {"vijesti": {"page_id": "vijesti", "collection_type": "news"}},
            "collection_items": {"vijesti": []},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "vijesti" in issues[0].message
        assert "vijesti-colllection" in issues[0].proposed_fix

    def test_multiple_empty_collections(self) -> None:
        """Test detection across multiple empty collections."""
        rule = EmptyCollectionRule()

        config_data = {
            "pages": {
                "blog": {"page_id": "blog", "collection_type": "blog"},
                "portfolio": {"page_id": "portfolio", "collection_type": "portfolio"},
            },
            "collection_items": {"blog": [], "portfolio": []},
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        affected_pages = {issue.affected_file for issue in issues}
        assert "pages/blog.yaml" in affected_pages
        assert "pages/portfolio.yaml" in affected_pages


class TestOrphanCollectionItemRule:
    """Test OrphanCollectionItemRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = OrphanCollectionItemRule()

        assert rule.rule_id == "COLL002"
        assert rule.category == CATEGORY_COLLECTIONS
        assert rule.description == "Detect collection items without parent collection page"

    def test_no_issues_when_no_items(self) -> None:
        """Test rule returns no issues when no collection items exist."""
        rule = OrphanCollectionItemRule()

        config_data = {"pages": {}, "collection_items": {}}

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_parent_exists(self) -> None:
        """Test no issues when parent collection page exists."""
        rule = OrphanCollectionItemRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {"blog": [{"item_id": "post-1"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_orphaned_items_no_page(self) -> None:
        """Test detection when parent page doesn't exist at all."""
        rule = OrphanCollectionItemRule()

        config_data = {
            "pages": {},  # No blog page
            "collection_items": {"blog": [{"item_id": "post-1"}, {"item_id": "post-2"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_COLLECTIONS
        assert issue.rule_id == "COLL002"
        assert "blog" in issue.message
        assert "2" in issue.message  # Item count
        assert "orphaned" in issue.message.lower()
        assert issue.affected_file == "pages/blog-colllection/"
        assert "collection_type" in issue.proposed_fix

    def test_detects_orphaned_items_page_exists_no_collection_type(self) -> None:
        """Test detection when page exists but is not a collection."""
        rule = OrphanCollectionItemRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog"}},  # No collection_type field
            "collection_items": {"blog": [{"item_id": "post-1"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "blog" in issues[0].message
        assert "orphaned" in issues[0].message.lower()

    def test_ignores_empty_collection_items(self) -> None:
        """Test rule ignores collections with zero items."""
        rule = OrphanCollectionItemRule()

        config_data = {"pages": {}, "collection_items": {"blog": []}}

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_universal_collection_handling(self) -> None:
        """Test rule works with ANY collection name."""
        rule = OrphanCollectionItemRule()

        config_data = {
            "pages": {},
            "collection_items": {"produkte": [{"item_id": "item-1"}]},  # German
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "produkte" in issues[0].message
        assert "produkte-colllection" in issues[0].affected_file

    def test_multiple_orphaned_collections(self) -> None:
        """Test detection across multiple orphaned collections."""
        rule = OrphanCollectionItemRule()

        config_data = {
            "pages": {},
            "collection_items": {
                "blog": [{"item_id": "post-1"}],
                "portfolio": [{"item_id": "project-1"}],
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        messages = [issue.message for issue in issues]
        assert any("blog" in msg for msg in messages)
        assert any("portfolio" in msg for msg in messages)


class TestCategoryWithoutCollectionRule:
    """Test CategoryWithoutCollectionRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = CategoryWithoutCollectionRule()

        assert rule.rule_id == "COLL003"
        assert rule.category == CATEGORY_COLLECTIONS
        assert rule.description == "Detect category pages referencing non-existent collection"

    def test_no_issues_when_no_categories(self) -> None:
        """Test rule returns no issues when no category pages exist."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {"home": {"page_id": "home"}},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_parent_collection_exists(self) -> None:
        """Test no issues when parent collection exists."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {
                "blog": {"page_id": "blog", "collection_type": "blog"},
                "category-tech": {
                    "page_id": "category-tech",
                    "is_category": True,
                    "parent_collection": "blog",
                },
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_category_without_parent(self) -> None:
        """Test detection of category page referencing non-existent collection."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {
                "category-tech": {
                    "page_id": "category-tech",
                    "is_category": True,
                    "parent_collection": "blog",  # Blog doesn't exist
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_COLLECTIONS
        assert issue.rule_id == "COLL003"
        assert "category-tech" in issue.message
        assert "blog" in issue.message
        assert issue.affected_file == "pages/category-tech.yaml"
        assert issue.field_path == "parent_collection"

    def test_ignores_non_category_pages(self) -> None:
        """Test rule ignores pages without is_category flag."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {
                "some-page": {
                    "page_id": "some-page",
                    "parent_collection": "blog",  # Has parent but not a category
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_ignores_category_without_parent_collection_field(self) -> None:
        """Test rule ignores category pages without parent_collection field."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {"category-tech": {"page_id": "category-tech", "is_category": True}}
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_parent_exists_but_not_collection(self) -> None:
        """Test detection when parent page exists but is not a collection."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {
                "blog": {"page_id": "blog"},  # Exists but no collection_type
                "category-tech": {
                    "page_id": "category-tech",
                    "is_category": True,
                    "parent_collection": "blog",
                },
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "blog" in issues[0].message

    def test_multiple_invalid_categories(self) -> None:
        """Test detection across multiple invalid category pages."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {
                "category-tech": {
                    "page_id": "category-tech",
                    "is_category": True,
                    "parent_collection": "blog",
                },
                "category-design": {
                    "page_id": "category-design",
                    "is_category": True,
                    "parent_collection": "portfolio",
                },
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        messages = [issue.message for issue in issues]
        assert any("blog" in msg for msg in messages)
        assert any("portfolio" in msg for msg in messages)

    def test_universal_collection_handling(self) -> None:
        """Test rule works with ANY collection name."""
        rule = CategoryWithoutCollectionRule()

        config_data = {
            "pages": {
                "categoria-tecnologia": {
                    "page_id": "categoria-tecnologia",
                    "is_category": True,
                    "parent_collection": "noticias",  # Spanish
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "noticias" in issues[0].message
