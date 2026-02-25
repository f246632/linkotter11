"""Tests for translation validation rules."""

from src_py.precompiler.rules.base import (
    CATEGORY_TRANSLATIONS,
    SEVERITY_ERROR,
    SEVERITY_WARNING,
)
from src_py.precompiler.rules.translations import (
    InconsistentTranslationStructureRule,
    MissingTranslationRule,
)


class TestMissingTranslationRule:
    """Test MissingTranslationRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = MissingTranslationRule()

        assert rule.rule_id == "TRANS001"
        assert rule.category == CATEGORY_TRANSLATIONS
        assert rule.description == "Detect missing translations for required fields"

    def test_no_issues_when_all_translations_present(self) -> None:
        """Test rule returns no issues when all translations present."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "title": {"en": "Home", "hr": "Naslovnica"},
                    "description": {"en": "Welcome", "hr": "Dobrodošli"},
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_missing_translation_in_title(self) -> None:
        """Test detection of missing translation in title field."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "title": {"en": "Home"},  # Missing Croatian!
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_ERROR
        assert issue.category == CATEGORY_TRANSLATIONS
        assert issue.rule_id == "TRANS001"
        assert "title" in issue.message
        assert "hr" in issue.message
        assert issue.affected_file == "pages/home.yaml"
        assert "title.hr" in issue.field_path
        assert issue.proposed_fix is not None

    def test_detects_missing_translation_in_description(self) -> None:
        """Test detection of missing translation in description field."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "description": {"en": "Welcome"},  # Missing Croatian!
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "description" in issues[0].message
        assert "hr" in issues[0].message

    def test_detects_multiple_missing_translations(self) -> None:
        """Test detection of multiple missing translations."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr", "de"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "title": {"en": "Home"},  # Missing hr and de
                    "description": {"en": "Welcome", "hr": "Dobrodošli"},  # Missing de
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 3  # title.hr, title.de, description.de

        # Check all missing languages are reported
        messages = [issue.message for issue in issues]
        assert any("title" in msg and "hr" in msg for msg in messages)
        assert any("title" in msg and "de" in msg for msg in messages)
        assert any("description" in msg and "de" in msg for msg in messages)

    def test_detects_missing_in_nested_structures(self) -> None:
        """Test detection in nested sections."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "heading": {"en": "Welcome"},  # Missing hr
                            "text": {"en": "Description", "hr": "Opis"},  # OK
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "heading" in issues[0].message
        assert "sections[0].heading.hr" in issues[0].field_path

    def test_detects_missing_in_collection_items(self) -> None:
        """Test detection in collection items."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "title": {"en": "My Post"},  # Missing hr
                        "description": {"en": "Post description", "hr": "Opis objave"},
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "title" in issues[0].message
        assert "hr" in issues[0].message
        assert "blog-colllection/post-1.yaml" in issues[0].affected_file

    def test_checks_meta_fields(self) -> None:
        """Test checks meta_title and meta_description fields."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "meta_title": {"en": "Home - Site"},  # Missing hr
                    "meta_description": {"en": "Welcome"},  # Missing hr
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        fields = [issue.field_path for issue in issues]
        assert any("meta_title" in f for f in fields)
        assert any("meta_description" in f for f in fields)

    def test_checks_labels_in_navigation(self) -> None:
        """Test checks label fields (for navigation, CTAs, etc.)."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "label": {"en": "Contact Us"},  # Missing hr
                                "href": "/contact/",
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "label" in issues[0].message

    def test_universal_collection_handling(self) -> None:
        """Test works with any collection type (not just 'blog')."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {"vijesti": {"page_id": "vijesti", "collection_type": "vijesti"}},
            "collection_items": {
                "vijesti": [
                    {
                        "item_id": "clanak-1",
                        "title": {"en": "News Article"},  # Missing hr
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "vijesti-colllection" in issues[0].affected_file

    def test_handles_single_language_site(self) -> None:
        """Test handles site with only one language."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "title": {"en": "Home"},  # Only English - OK
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_handles_list_of_translated_items(self) -> None:
        """Test handles arrays of items with translations."""
        rule = MissingTranslationRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": [
                                {
                                    "title": {"en": "Item 1"},  # Missing hr
                                    "text": {"en": "Text", "hr": "Tekst"},
                                },
                                {
                                    "title": {"en": "Item 2", "hr": "Stavka 2"},
                                    "text": {"en": "Text"},  # Missing hr
                                },
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 2  # items[0].title.hr and items[1].text.hr


class TestInconsistentTranslationStructureRule:
    """Test InconsistentTranslationStructureRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = InconsistentTranslationStructureRule()

        assert rule.rule_id == "TRANS002"
        assert rule.category == CATEGORY_TRANSLATIONS
        assert rule.description == "Detect inconsistent translation structures"

    def test_no_issues_when_structure_consistent(self) -> None:
        """Test rule returns no issues when structure is consistent."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": {
                                "en": [
                                    {"title": "Item 1"},
                                    {"title": "Item 2"},
                                    {"title": "Item 3"},
                                ],
                                "hr": [
                                    {"title": "Stavka 1"},
                                    {"title": "Stavka 2"},
                                    {"title": "Stavka 3"},
                                ],
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_inconsistent_array_length(self) -> None:
        """Test detection of inconsistent array lengths."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": {
                                "en": [
                                    {"title": "Item 1"},
                                    {"title": "Item 2"},
                                    {"title": "Item 3"},
                                ],
                                "hr": [
                                    {"title": "Stavka 1"},
                                    {"title": "Stavka 2"},
                                    # Missing 3rd item!
                                ],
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
        assert issue.category == CATEGORY_TRANSLATIONS
        assert issue.rule_id == "TRANS002"
        assert "Inconsistent array lengths" in issue.message
        assert "en: 3" in issue.message
        assert "hr: 2" in issue.message
        assert issue.affected_file == "pages/home.yaml"
        assert issue.proposed_fix is not None

    def test_detects_missing_keys_in_object(self) -> None:
        """Test detection of missing keys in translated objects."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "en": {
                                    "label": "Contact",
                                    "subtitle": "Get in touch",
                                },
                                "hr": {
                                    "label": "Kontakt",
                                    # Missing "subtitle" key!
                                },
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
        assert "hr" in issue.message
        assert "subtitle" in issue.message
        assert issue.field_path.endswith(".hr")

    def test_detects_extra_keys_in_object(self) -> None:
        """Test detection of extra keys in one language."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "cta": {
                                "en": {
                                    "label": "Contact",
                                },
                                "hr": {
                                    "label": "Kontakt",
                                    "extra_field": "Extra",  # Extra key in Croatian
                                },
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "en" in issues[0].message
        assert "extra_field" in issues[0].message

    def test_handles_three_languages(self) -> None:
        """Test handles sites with 3+ languages."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr", "de"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": {
                                "en": [{"title": "Item 1"}, {"title": "Item 2"}],
                                "hr": [{"title": "Stavka 1"}, {"title": "Stavka 2"}],
                                "de": [{"title": "Artikel 1"}],  # Missing 2nd item
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "de: 1" in issues[0].message

    def test_ignores_non_language_dicts(self) -> None:
        """Test ignores dictionaries that are not language translations."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "settings": {
                                "color": "blue",
                                "size": "large",
                                # Not a language dict - should be ignored
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_in_collection_items(self) -> None:
        """Test detection in collection items."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {
                "blog": [
                    {
                        "item_id": "post-1",
                        "sections": [
                            {
                                "items": {
                                    "en": [{"title": "A"}, {"title": "B"}],
                                    "hr": [{"title": "A"}],  # Missing B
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

    def test_handles_deeply_nested_structures(self) -> None:
        """Test detection in deeply nested structures."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "columns": [
                                {
                                    "nested": {
                                        "items": {
                                            "en": [{"a": 1}, {"b": 2}],
                                            "hr": [{"a": 1}],  # Missing item
                                        }
                                    }
                                }
                            ]
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "en: 2" in issues[0].message
        assert "hr: 1" in issues[0].message

    def test_requires_at_least_two_languages(self) -> None:
        """Test rule requires at least 2 languages to compare."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": {
                                "en": [{"title": "Item 1"}],
                                # Only one language - nothing to compare
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_language_dict_with_only_one_language_present(self) -> None:
        """Test handles language dict where only one language has data."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": {
                                "en": [{"title": "Item 1"}],
                                # hr key missing - only one language present in dict
                            }
                        }
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        # With only one language present, can't compare structure
        assert len(issues) == 0

    def test_check_language_dict_consistency_with_single_language(self) -> None:
        """Test _check_language_dict_consistency with only one language present."""
        rule = InconsistentTranslationStructureRule()

        # Call the method directly to ensure coverage
        lang_dict = {"en": [{"title": "Item 1"}]}  # Only one language
        languages = ["en", "hr"]

        issues = rule._check_language_dict_consistency(
            lang_dict, "test.yaml", languages, "test_field"
        )
        # Should return empty list when < 2 languages present
        assert len(issues) == 0

    def test_multiple_inconsistencies_in_page(self) -> None:
        """Test detects multiple inconsistencies in same page."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "items": {
                                "en": [{"title": "A"}, {"title": "B"}],
                                "hr": [{"title": "A"}],  # Inconsistent length
                            }
                        },
                        {
                            "features": {
                                "en": {"title": "Feature", "desc": "Description"},
                                "hr": {"title": "Značajka"},  # Missing "desc" key
                            }
                        },
                    ],
                }
            },
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        # One for array length, one for missing key
        messages = [issue.message for issue in issues]
        assert any("array lengths" in msg for msg in messages)
        assert any("missing keys" in msg for msg in messages)

    def test_universal_collection_handling(self) -> None:
        """Test works with any collection type."""
        rule = InconsistentTranslationStructureRule()

        config_data = {
            "site_config": {"languages": ["en", "hr"]},
            "pages": {"products": {"page_id": "products", "collection_type": "products"}},
            "collection_items": {
                "products": [
                    {
                        "item_id": "product-1",
                        "features": {
                            "en": [{"name": "A"}, {"name": "B"}],
                            "hr": [{"name": "A"}],
                        },
                    }
                ]
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "products-colllection" in issues[0].affected_file
