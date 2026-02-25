"""Tests for navigation validation rules."""


from src_py.precompiler.rules.base import CATEGORY_NAVIGATION, SEVERITY_ERROR, SEVERITY_WARNING
from src_py.precompiler.rules.navigation import BrokenNavigationLinkRule, MegaMenuStructureRule


class TestBrokenNavigationLinkRule:
    """Test BrokenNavigationLinkRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = BrokenNavigationLinkRule()

        assert rule.rule_id == "NAV001"
        assert rule.category == CATEGORY_NAVIGATION
        assert rule.description == "Detect navigation links pointing to non-existent pages"

    def test_no_issues_when_all_links_valid(self) -> None:
        """Test no issues when all navigation links are valid."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "Home", "href": "/"},
                            {"label": "About", "href": "/about/"},
                        ]
                    }
                },
            },
            "pages": {"about": {"slug": {"en": "about"}}},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_broken_link_to_missing_page(self) -> None:
        """Test detection of broken link to non-existent page."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "About", "href": "/about/"},  # Page doesn't exist
                        ]
                    }
                },
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_NAVIGATION
        assert issue.rule_id == "NAV001"
        assert "/about/" in issue.message
        assert issue.affected_file == "site_config.yaml"
        assert "navigation.main.en[0].href" == issue.field_path

    def test_detects_broken_submenu_link(self) -> None:
        """Test detection of broken link in submenu."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Services",
                                "href": "/services/",
                                "submenu": [
                                    {"label": "Consulting", "href": "/consulting/"},  # Missing
                                ],
                            }
                        ]
                    }
                },
            },
            "pages": {"services": {"slug": {"en": "services"}}},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "submenu" in issue.message
        assert "/consulting/" in issue.message
        assert "navigation.main.en[0].submenu[0].href" == issue.field_path

    def test_detects_broken_mega_menu_link(self) -> None:
        """Test detection of broken link in mega menu."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [
                                        {
                                            "title": "Software",
                                            "items": [
                                                {
                                                    "label": "App A",
                                                    "href": "/app-a/",  # Missing
                                                }
                                            ],
                                        }
                                    ]
                                },
                            }
                        ]
                    }
                },
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "mega menu" in issue.message
        assert "/app-a/" in issue.message
        assert "navigation.main.en[0].mega_menu.groups[0].items[0].href" == issue.field_path

    def test_ignores_external_links(self) -> None:
        """Test rule ignores external HTTP/HTTPS links."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "Google", "href": "https://google.com"},
                            {"label": "Example", "href": "http://example.com"},
                        ]
                    }
                },
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_ignores_anchor_links(self) -> None:
        """Test rule ignores anchor/hash links."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {"main": {"en": [{"label": "Section", "href": "#features"}]}},
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_ignores_special_protocols(self) -> None:
        """Test rule ignores mailto, tel, etc."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "Email", "href": "mailto:contact@example.com"},
                            {"label": "Phone", "href": "tel:+1234567890"},
                        ]
                    }
                },
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_validates_links_to_collection_items(self) -> None:
        """Test validation of links to collection items (ADR-005 L1)."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "Post", "href": "/my-post/"},  # Collection item
                        ]
                    }
                },
            },
            "pages": {"blog": {"collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {"item_id": "post-1", "slug": {"en": "my-post"}},  # Valid L1 URL
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_validates_links_to_category_archives(self) -> None:
        """Test validation of links to category archives (ADR-005 L1)."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "SEO", "href": "/seo/"},  # Category archive at L1
                        ]
                    }
                },
            },
            "pages": {
                "blog": {
                    "collection_type": "blog",
                    "categories": [{"id": "seo", "slug": {"en": "seo"}}],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_checks_multiple_languages_independently(self) -> None:
        """Test that links are checked per-language."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en", "hr"],
                "navigation": {
                    "main": {
                        "en": [{"label": "About", "href": "/about/"}],
                        "hr": [{"label": "O nama", "href": "/o-nama/"}],
                    }
                },
            },
            "pages": {
                "about": {"slug": {"en": "about", "hr": "invalid-slug"}},  # hr link will break
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "[hr]" in issue.message
        assert "/o-nama/" in issue.message

    def test_homepage_always_valid(self) -> None:
        """Test that homepage (/) is always considered valid."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {"main": {"en": [{"label": "Home", "href": "/"}]}},
            },
            "pages": {},  # No pages defined
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_multiple_broken_links(self) -> None:
        """Test detection of multiple broken links."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "About", "href": "/about/"},  # Missing
                            {"label": "Contact", "href": "/contact/"},  # Missing
                        ]
                    }
                },
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        hrefs = [issue.message for issue in issues]
        assert any("/about/" in href for href in hrefs)
        assert any("/contact/" in href for href in hrefs)

    def test_handles_empty_navigation(self) -> None:
        """Test rule handles empty navigation gracefully."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {"languages": ["en"], "navigation": {}},
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_handles_missing_href(self) -> None:
        """Test rule handles navigation items without href."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en"],
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "No Link"},  # No href field
                        ]
                    }
                },
            },
            "pages": {},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_handles_non_multilingual_slugs(self) -> None:
        """Test handling of pages with non-multilingual slugs."""
        rule = BrokenNavigationLinkRule()

        config_data = {
            "site_config": {
                "languages": ["en", "hr"],
                "navigation": {
                    "main": {
                        "en": [{"label": "About", "href": "/about/"}],
                        "hr": [{"label": "O nama", "href": "/about/"}],
                    }
                },
            },
            "pages": {"about": {"slug": "about"}},  # String, not dict
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # Should work for both languages
        assert len(issues) == 0


class TestMegaMenuStructureRule:
    """Test MegaMenuStructureRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = MegaMenuStructureRule()

        assert rule.rule_id == "NAV002"
        assert rule.category == CATEGORY_NAVIGATION
        assert rule.description == "Validate mega menu structure constraints"

    def test_no_issues_when_structure_valid(self) -> None:
        """Test no issues when mega menu structure is valid."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [
                                        {
                                            "title": "Group 1",
                                            "items": [{"label": "Item 1", "href": "/item1/"}],
                                        },
                                        {
                                            "title": "Group 2",
                                            "items": [{"label": "Item 2", "href": "/item2/"}],
                                        },
                                    ],
                                    "cta": {"label": "Get Started", "href": "/signup/"},
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_too_many_groups(self) -> None:
        """Test detection of too many groups in mega menu."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [
                                        {"title": f"Group {i}", "items": []}
                                        for i in range(5)  # 5 groups, max is 4
                                    ]
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert issue.category == CATEGORY_NAVIGATION
        assert issue.rule_id == "NAV002"
        assert "5 groups" in issue.message
        assert "max 4" in issue.message
        assert issue.field_path == "navigation.main.en[0].mega_menu.groups"

    def test_detects_missing_cta_href(self) -> None:
        """Test detection of CTA button without href."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [],
                                    "cta": {"label": "Click Me"},  # Missing href
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "CTA" in issue.message
        assert "missing href" in issue.message
        assert issue.field_path == "navigation.main.en[0].mega_menu.cta.href"

    def test_detects_empty_cta_href(self) -> None:
        """Test detection of CTA button with empty href."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [],
                                    "cta": {"label": "Click Me", "href": ""},  # Empty href
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "CTA" in issues[0].message

    def test_detects_nested_submenu_in_mega_menu(self) -> None:
        """Test detection of nested submenu (exceeds 2 levels)."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [
                                        {
                                            "title": "Group",
                                            "items": [
                                                {
                                                    "label": "Item",
                                                    "href": "/item/",
                                                    "submenu": [],  # Level 3!
                                                }
                                            ],
                                        }
                                    ]
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "nested submenu" in issue.message
        assert "exceeds 2 levels" in issue.message

    def test_detects_nested_mega_menu_in_mega_menu(self) -> None:
        """Test detection of nested mega menu (exceeds 2 levels)."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [
                                        {
                                            "title": "Group",
                                            "items": [
                                                {
                                                    "label": "Item",
                                                    "href": "/item/",
                                                    "mega_menu": {},  # Nested mega menu!
                                                }
                                            ],
                                        }
                                    ]
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "nested" in issues[0].message.lower()

    def test_checks_multiple_languages(self) -> None:
        """Test checking across multiple languages."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [{"title": f"Group {i}"} for i in range(5)]
                                },
                            }
                        ],
                        "hr": [
                            {
                                "label": "Proizvodi",
                                "mega_menu": {
                                    "groups": [{"title": f"Grupa {i}"} for i in range(6)]
                                },
                            }
                        ],
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        # One issue per language
        languages = [issue.message for issue in issues]
        assert any("[en]" in msg for msg in languages)
        assert any("[hr]" in msg for msg in languages)

    def test_max_groups_constant(self) -> None:
        """Test that MAX_GROUPS is set to 4."""
        rule = MegaMenuStructureRule()
        assert rule.MAX_GROUPS == 4

    def test_max_nesting_levels_constant(self) -> None:
        """Test that MAX_NESTING_LEVELS is set to 2."""
        rule = MegaMenuStructureRule()
        assert rule.MAX_NESTING_LEVELS == 2

    def test_handles_missing_mega_menu(self) -> None:
        """Test rule handles navigation items without mega menu."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {"label": "About", "href": "/about/"},  # No mega menu
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_handles_mega_menu_without_cta(self) -> None:
        """Test rule handles mega menu without CTA button."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [{"title": "Group", "items": []}],
                                    # No CTA
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_allows_exactly_max_groups(self) -> None:
        """Test that exactly MAX_GROUPS is allowed."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [
                                        {"title": f"Group {i}", "items": []} for i in range(4)
                                    ]  # Exactly 4
                                },
                            }
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_multiple_mega_menus_with_issues(self) -> None:
        """Test detection across multiple mega menus."""
        rule = MegaMenuStructureRule()

        config_data = {
            "site_config": {
                "navigation": {
                    "main": {
                        "en": [
                            {
                                "label": "Products",
                                "mega_menu": {
                                    "groups": [{"title": f"G{i}"} for i in range(5)]  # Too many
                                },
                            },
                            {
                                "label": "Services",
                                "mega_menu": {"cta": {"label": "CTA"}},  # Missing href
                            },
                        ]
                    }
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        messages = [issue.message for issue in issues]
        assert any("5 groups" in msg for msg in messages)
        assert any("CTA" in msg for msg in messages)
