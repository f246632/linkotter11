"""Tests for asset validation rules."""

from pathlib import Path
from tempfile import TemporaryDirectory

from src_py.precompiler.rules.assets import MissingAltTextRule, MissingImageFileRule
from src_py.precompiler.rules.base import (
    CATEGORY_ASSETS,
    SEVERITY_ERROR,
    SEVERITY_WARNING,
)


class TestMissingImageFileRule:
    """Test MissingImageFileRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = MissingImageFileRule()

        assert rule.rule_id == "ASSET001"
        assert rule.category == CATEGORY_ASSETS
        assert rule.description == "Detect image references pointing to non-existent files"

    def test_no_issues_when_no_images(self) -> None:
        """Test rule returns no issues for pages without images."""
        rule = MissingImageFileRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "title": "Home"}},
            "collection_items": {},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_no_project_root(self) -> None:
        """Test rule skips validation when project_root not provided."""
        rule = MissingImageFileRule()

        config_data = {
            "pages": {
                "home": {"page_id": "home", "logo": "images/logo.png"}  # File doesn't exist
            },
            "project_root": "",  # No project root
        }

        issues = rule.check(config_data)
        assert len(issues) == 0  # Validation skipped

    def test_detects_missing_top_level_image(self) -> None:
        """Test detection of missing top-level image field."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {"home": {"page_id": "home", "logo": "images/logo.png"}},
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 1

            issue = issues[0]
            assert issue.severity == SEVERITY_ERROR
            assert issue.category == CATEGORY_ASSETS
            assert issue.rule_id == "ASSET001"
            assert "logo.png" in issue.message
            assert issue.affected_file == "pages/home.yaml"
            assert issue.field_path == "logo"

    def test_no_issues_when_image_exists(self) -> None:
        """Test no issues when referenced image file exists."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            # Create image file
            img_dir = Path(tmpdir) / "images"
            img_dir.mkdir()
            (img_dir / "logo.png").write_text("fake image")

            config_data = {
                "pages": {"home": {"page_id": "home", "logo": "images/logo.png"}},
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 0

    def test_detects_missing_section_image(self) -> None:
        """Test detection of missing image in section."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {
                    "home": {
                        "page_id": "home",
                        "sections": [
                            {"type": "hero", "image": "images/hero.jpg"}  # Missing
                        ],
                    }
                },
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 1

            issue = issues[0]
            assert "hero.jpg" in issue.message
            assert issue.field_path == "sections[0].image"

    def test_detects_missing_nested_item_image(self) -> None:
        """Test detection of missing image in nested items array."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {
                    "home": {
                        "page_id": "home",
                        "sections": [
                            {
                                "type": "features",
                                "features": [
                                    {"icon": "icons/feature1.svg"},  # Missing
                                    {"icon": "icons/feature2.svg"},  # Missing
                                ],
                            }
                        ],
                    }
                },
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 2

            paths = [issue.field_path for issue in issues]
            assert "sections[0].features[0].icon" in paths
            assert "sections[0].features[1].icon" in paths

    def test_checks_collection_items(self) -> None:
        """Test rule checks collection items."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
                "collection_items": {
                    "blog": [
                        {"item_id": "post-1", "image": "images/post1.jpg"}  # Missing
                    ]
                },
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 1

            issue = issues[0]
            assert "post1.jpg" in issue.message
            assert issue.affected_file == "pages/blog-colllection/post-1.yaml"

    def test_handles_multiple_image_fields(self) -> None:
        """Test detection across multiple image field types."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {
                    "home": {
                        "page_id": "home",
                        "logo": "logo.png",
                        "favicon": "favicon.ico",
                        "og_image": "og.jpg",
                    }
                },
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 3

            fields = {issue.field_path for issue in issues}
            assert "logo" in fields
            assert "favicon" in fields
            assert "og_image" in fields

    def test_ignores_non_string_image_values(self) -> None:
        """Test rule handles non-string image values gracefully."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {
                    "home": {
                        "page_id": "home",
                        "logo": {"src": "logo.png", "alt": "Logo"},  # Object, not string
                        "image": None,  # None value
                    }
                },
                "project_root": tmpdir,
            }

            # Should not raise errors
            issues = rule.check(config_data)
            # Only checks string values, so no issues
            assert len(issues) == 0

    def test_checks_team_gallery_arrays(self) -> None:
        """Test detection in team/gallery arrays."""
        rule = MissingImageFileRule()

        with TemporaryDirectory() as tmpdir:
            config_data = {
                "pages": {
                    "about": {
                        "page_id": "about",
                        "sections": [
                            {
                                "type": "team",
                                "team": [
                                    {"name": "John", "photo": "team/john.jpg"},
                                    {"name": "Jane", "photo": "team/jane.jpg"},
                                ],
                            }
                        ],
                    }
                },
                "project_root": tmpdir,
            }

            issues = rule.check(config_data)
            assert len(issues) == 2

            messages = [issue.message for issue in issues]
            assert any("john.jpg" in msg for msg in messages)
            assert any("jane.jpg" in msg for msg in messages)


class TestMissingAltTextRule:
    """Test MissingAltTextRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = MissingAltTextRule()

        assert rule.rule_id == "ASSET002"
        assert rule.category == CATEGORY_ASSETS
        assert rule.description == "Detect images without alt text (accessibility)"

    def test_no_issues_when_no_images(self) -> None:
        """Test rule returns no issues for pages without images."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "title": "Home"}},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_alt_text_present(self) -> None:
        """Test no issues when alt text is provided."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "logo": "logo.png",
                    "logo_alt": "Company Logo",
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_missing_alt_for_logo(self) -> None:
        """Test detection of missing alt text for logo."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "logo": "logo.png"}}  # No logo_alt
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert issue.category == CATEGORY_ASSETS
        assert issue.rule_id == "ASSET002"
        assert "logo" in issue.message
        assert "alt" in issue.message.lower()
        assert issue.affected_file == "pages/home.yaml"
        assert issue.field_path == "logo"
        assert "logo_alt" in issue.proposed_fix

    def test_detects_missing_alt_for_og_image(self) -> None:
        """Test detection for og_image."""
        rule = MissingAltTextRule()

        config_data = {"pages": {"home": {"page_id": "home", "og_image": "og.jpg"}}}

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "og_image" in issues[0].message
        assert "og_image_alt" in issues[0].proposed_fix

    def test_detects_missing_alt_in_section(self) -> None:
        """Test detection of missing alt text in section."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {"type": "hero", "image": "hero.jpg"}  # No image_alt
                    ],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "image" in issue.message
        assert issue.field_path == "sections[0].image"

    def test_detects_missing_alt_in_features_array(self) -> None:
        """Test detection in features array."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [
                        {
                            "type": "features",
                            "features": [
                                {"icon": "icon1.svg"},  # No icon_alt
                                {"icon": "icon2.svg"},  # No icon_alt
                            ],
                        }
                    ],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 2

        paths = [issue.field_path for issue in issues]
        assert "sections[0].features[0].icon" in paths
        assert "sections[0].features[1].icon" in paths

    def test_checks_team_photos(self) -> None:
        """Test detection for team photos."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "about": {
                    "page_id": "about",
                    "sections": [
                        {
                            "type": "team",
                            "team": [
                                {"name": "John", "photo": "john.jpg"}  # No photo_alt
                            ],
                        }
                    ],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "photo" in issues[0].message

    def test_checks_collection_items(self) -> None:
        """Test rule checks collection items."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {"blog": {"page_id": "blog", "collection_type": "blog"}},
            "collection_items": {
                "blog": [{"item_id": "post-1", "image": "post.jpg"}]  # No image_alt
            },
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.affected_file == "pages/blog-colllection/post-1.yaml"

    def test_handles_background_images(self) -> None:
        """Test detection for background_image fields."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "sections": [{"background_image": "bg.jpg"}],  # No background_image_alt
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "background_image" in issues[0].message

    def test_ignores_non_string_image_values(self) -> None:
        """Test rule handles non-string image values gracefully."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "logo": {"src": "logo.png"},  # Object, not string
                    "image": None,  # None value
                }
            }
        }

        # Should not raise errors
        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_multiple_images_missing_alt(self) -> None:
        """Test detection across multiple images."""
        rule = MissingAltTextRule()

        config_data = {
            "pages": {
                "home": {
                    "page_id": "home",
                    "logo": "logo.png",
                    "og_image": "og.jpg",
                    "sections": [{"image": "hero.jpg"}],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 3

        fields = {issue.field_path for issue in issues}
        assert "logo" in fields
        assert "og_image" in fields
        assert "sections[0].image" in fields
