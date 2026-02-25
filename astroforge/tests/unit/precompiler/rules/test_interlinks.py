"""Tests for interlink validation rules."""

from src_py.precompiler.rules.base import (
    CATEGORY_INTERLINKS,
    SEVERITY_ERROR,
    SEVERITY_SUGGESTION,
    SEVERITY_WARNING,
)
from src_py.precompiler.rules.interlinks import (
    BrokenInternalLinkRule,
    DuplicateLinkTargetsRule,
    ExternalLinkAttributesRule,
)


class TestBrokenInternalLinkRule:
    """Test BrokenInternalLinkRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = BrokenInternalLinkRule()

        assert rule.rule_id == "LINK001"
        assert rule.category == CATEGORY_INTERLINKS
        assert rule.description == "Detect internal links pointing to non-existent pages"

    def test_no_issues_when_no_links(self) -> None:
        """Test rule returns no issues for site without internal links."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "slug": "", "title": "Home"}},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_links_valid(self) -> None:
        """Test no issues when all internal links point to existing pages."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [{"cta": {"href": "/about/"}}],
                },
                "about": {"page_id": "about", "slug": "about"},
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_broken_internal_link(self) -> None:
        """Test detection of broken internal link."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [{"cta": {"href": "/missing-page/"}}],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_INTERLINKS
        assert issue.rule_id == "LINK001"
        assert "missing-page" in issue.message
        assert issue.affected_file == "pages/home.yaml"
        assert "cta.href" in issue.field_path
        assert issue.proposed_fix is not None

    def test_handles_links_without_trailing_slash(self) -> None:
        """Test handles links with and without trailing slashes."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [
                        {"cta": {"href": "/about"}},  # No trailing slash
                    ],
                },
                "about": {"page_id": "about", "slug": "about"},
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Should normalize and find the page
        assert len(issues) == 0

    def test_detects_broken_link_in_collection_item(self) -> None:
        """Test detection of broken link in collection item."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog", "slug": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "slug": "post-1",
                        "sections": [{"cta": {"href": "/non-existent/"}}],
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "non-existent" in issues[0].message
        assert "blog-colllection/post-1.yaml" in issues[0].affected_file

    def test_ignores_external_links(self) -> None:
        """Test rule ignores external links."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [
                        {"cta": {"href": "https://example.com"}},
                        {"cta": {"href": "//cdn.example.com"}},
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_handles_nested_link_structures(self) -> None:
        """Test detection in deeply nested structures."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "/valid/"}},
                                {"nested": {"deep": {"link": {"href": "/broken/"}}}},
                            ]
                        }
                    ],
                },
                "valid": {"page_id": "valid", "slug": "valid"},
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "broken" in issues[0].message
        assert "nested.deep.link.href" in issues[0].field_path

    def test_checks_collection_item_urls(self) -> None:
        """Test validates links to collection items (ADR-005 flattened URLs)."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [{"cta": {"href": "/my-blog-post/"}}],
                },
                "blog": {"page_id": "blog", "collection_type": "blog", "slug": "blog"},
            },
            "collection_items": {"blog": [{"item_id": "post-1", "slug": "my-blog-post"}]},
        }

        issues = rule.check(config_data)
        # Link to /my-blog-post/ should be valid (flattened URL per ADR-005)
        assert len(issues) == 0

    def test_checks_category_urls(self) -> None:
        """Test validates links to category pages (ADR-005 flattened URLs)."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [{"cta": {"href": "/technology/"}}],
                },
                "blog": {
                    "page_id": "blog",
                    "collection_type": "blog",
                    "slug": "blog",
                    "categories": [{"slug": "technology", "name": "Technology"}],
                },
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Link to /technology/ should be valid (flattened category URL)
        assert len(issues) == 0

    def test_universal_collection_handling(self) -> None:
        """Test works with any collection type (not just 'blog')."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [{"cta": {"href": "/vijest-1/"}}],
                },
                "vijesti": {
                    "page_id": "vijesti",
                    "collection_type": "vijesti",
                    "slug": "vijesti",
                },
            },
            "collection_items": {"vijesti": [{"item_id": "vijest-1", "slug": "vijest-1"}]},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_handles_slug_starting_with_slash(self) -> None:
        """Test handles pages with slug starting with /."""
        rule = BrokenInternalLinkRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "slug": "",
                    "sections": [{"cta": {"href": "/special-page/"}}],
                },
                "special": {
                    "page_id": "special",
                    "slug": "/special-page",  # Starts with /
                },
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0


class TestExternalLinkAttributesRule:
    """Test ExternalLinkAttributesRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = ExternalLinkAttributesRule()

        assert rule.rule_id == "LINK002"
        assert rule.category == CATEGORY_INTERLINKS
        assert rule.description == "Ensure external links have proper security/SEO attributes"

    def test_no_issues_when_no_external_links(self) -> None:
        """Test rule returns no issues for site without external links."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [{"cta": {"href": "/about/"}}],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_external_link_has_noopener(self) -> None:
        """Test no issues when external link with target=_blank has noopener."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "href": "https://example.com",
                                "target": "_blank",
                                "rel": "noopener",
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_target_blank_without_noopener(self) -> None:
        """Test detection of target=_blank without rel=noopener."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "href": "https://example.com",
                                "target": "_blank",
                                # Missing rel="noopener"!
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert issue.category == CATEGORY_INTERLINKS
        assert issue.rule_id == "LINK002"
        assert "noopener" in issue.message
        assert "security risk" in issue.message
        assert issue.affected_file == "pages/home.yaml"
        assert issue.proposed_fix is not None

    def test_accepts_noopener_nofollow_combination(self) -> None:
        """Test accepts rel='noopener nofollow' as valid."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "href": "https://example.com",
                                "target": "_blank",
                                "rel": "noopener nofollow",
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_warning_for_external_link_without_target(self) -> None:
        """Test no warning for external link without target=_blank."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "href": "https://example.com",
                                # No target="_blank", so noopener not required
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_issue_in_collection_items(self) -> None:
        """Test detection in collection items."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "sections": [
                            {
                                "cta": {
                                    "href": "https://external.com",
                                    "target": "_blank",
                                }
                            }
                        ],
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "blog-colllection/post-1.yaml" in issues[0].affected_file

    def test_handles_protocol_relative_urls(self) -> None:
        """Test handles protocol-relative URLs (//example.com)."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "href": "//cdn.example.com",
                                "target": "_blank",
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "noopener" in issues[0].message

    def test_checks_multiple_external_links(self) -> None:
        """Test detects multiple issues in same page."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "https://site1.com", "target": "_blank"}},
                                {"cta": {"href": "https://site2.com", "target": "_blank"}},
                                {"cta": {"href": "https://site3.com", "target": "_blank"}},
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 3

    def test_handles_empty_href(self) -> None:
        """Test handles empty href gracefully."""
        rule = ExternalLinkAttributesRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "href": "",  # Empty string
                                "target": "_blank",
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Empty href is not external, so no issue
        assert len(issues) == 0

    def test_is_external_url_with_empty_string(self) -> None:
        """Test _is_external_url returns False for empty string."""
        rule = ExternalLinkAttributesRule()

        # Test the method directly to ensure coverage
        assert rule._is_external_url("") is False
        assert rule._is_external_url("https://example.com") is True


class TestDuplicateLinkTargetsRule:
    """Test DuplicateLinkTargetsRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = DuplicateLinkTargetsRule()

        assert rule.rule_id == "LINK003"
        assert rule.category == CATEGORY_INTERLINKS
        assert rule.description == "Detect excessive duplicate links in sections"

    def test_no_issues_when_no_duplicates(self) -> None:
        """Test rule returns no issues when no duplicate links."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "/page1/"}},
                                {"cta": {"href": "/page2/"}},
                                {"cta": {"href": "/page3/"}},
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_duplicates_below_threshold(self) -> None:
        """Test no issues when duplicates below threshold (4)."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},  # 3 times - OK
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_excessive_duplicates(self) -> None:
        """Test detection of excessive duplicate links."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},  # 4 times - triggers rule
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_SUGGESTION
        assert issue.category == CATEGORY_INTERLINKS
        assert issue.rule_id == "LINK003"
        assert "contact" in issue.message
        assert "4 times" in issue.message
        assert issue.affected_file == "pages/home.yaml"
        assert "sections[0]" in issue.field_path

    def test_counts_per_section(self) -> None:
        """Test duplicates counted per section, not globally."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                            ]
                        },
                        {
                            "items": [
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                            ]
                        },
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # 2 per section = no issues (threshold is 4)
        assert len(issues) == 0

    def test_detects_in_collection_items(self) -> None:
        """Test detection in collection items."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "sections": [
                            {
                                "items": [
                                    {"cta": {"href": "/buy/"}},
                                    {"cta": {"href": "/buy/"}},
                                    {"cta": {"href": "/buy/"}},
                                    {"cta": {"href": "/buy/"}},
                                    {"cta": {"href": "/buy/"}},  # 5 times
                                ]
                            }
                        ],
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "5 times" in issues[0].message
        assert "blog-colllection/post-1.yaml" in issues[0].affected_file

    def test_handles_deeply_nested_links(self) -> None:
        """Test finds duplicate links in deeply nested structures."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "columns": [
                                {"item": {"cta": {"href": "/same/"}}},
                                {"item": {"nested": {"link": {"href": "/same/"}}}},
                                {"item": {"cta": {"href": "/same/"}}},
                                {"item": {"cta": {"href": "/same/"}}},
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "4 times" in issues[0].message

    def test_multiple_duplicate_targets_in_section(self) -> None:
        """Test detects multiple different duplicate targets."""
        rule = DuplicateLinkTargetsRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},
                                {"cta": {"href": "/contact/"}},  # 4 times
                                {"cta": {"href": "/buy/"}},
                                {"cta": {"href": "/buy/"}},
                                {"cta": {"href": "/buy/"}},
                                {"cta": {"href": "/buy/"}},  # 4 times
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Should detect both duplicates
        assert len(issues) == 2

        messages = [issue.message for issue in issues]
        assert any("contact" in msg for msg in messages)
        assert any("buy" in msg for msg in messages)
