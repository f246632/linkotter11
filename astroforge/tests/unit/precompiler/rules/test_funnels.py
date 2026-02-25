"""Tests for funnel validation rules."""

from src_py.precompiler.rules.base import (
    CATEGORY_FUNNELS,
    SEVERITY_SUGGESTION,
    SEVERITY_WARNING,
)
from src_py.precompiler.rules.funnels import (
    FunnelWithoutConversionGoalRule,
    IncompleteFunnelStepsRule,
)


class TestIncompleteFunnelStepsRule:
    """Test IncompleteFunnelStepsRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = IncompleteFunnelStepsRule()

        assert rule.rule_id == "FUNNEL001"
        assert rule.category == CATEGORY_FUNNELS
        assert rule.description == "Detect sales funnels with missing steps"

    def test_no_issues_when_no_funnels(self) -> None:
        """Test rule returns no issues for pages without funnels."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {"home": {"page_id": "home", "title": "Home"}},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_funnel_complete(self) -> None:
        """Test no issues when funnel has all AIDA steps."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "page_id": "landing",
                    "sections": [
                        {"funnel_id": "saas-signup", "funnel_step": "awareness"},
                        {"funnel_id": "saas-signup", "funnel_step": "interest"},
                        {"funnel_id": "saas-signup", "funnel_step": "decision"},
                        {"funnel_id": "saas-signup", "funnel_step": "action"},
                    ],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_missing_steps(self) -> None:
        """Test detection of missing funnel steps."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "page_id": "landing",
                    "sections": [
                        {"funnel_id": "saas-signup", "funnel_step": "awareness"},
                        {"funnel_id": "saas-signup", "funnel_step": "action"},
                        # Missing: interest, decision
                    ],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_WARNING
        assert issue.category == CATEGORY_FUNNELS
        assert issue.rule_id == "FUNNEL001"
        assert "saas-signup" in issue.message
        assert "interest" in issue.message.lower()
        assert "decision" in issue.message.lower()
        assert "awareness" in issue.message  # Shows what it has

    def test_detects_only_one_step(self) -> None:
        """Test detection when funnel has only one step."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [{"funnel_id": "basic", "funnel_step": "action"}]  # Only action
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert "awareness" in issue.message.lower()
        assert "interest" in issue.message.lower()
        assert "decision" in issue.message.lower()

    def test_handles_case_insensitive_steps(self) -> None:
        """Test rule handles mixed case step names."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {"funnel_id": "test", "funnel_step": "AWARENESS"},
                        {"funnel_id": "test", "funnel_step": "Interest"},
                        {"funnel_id": "test", "funnel_step": "Decision"},
                        {"funnel_id": "test", "funnel_step": "ACTION"},
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0  # All steps present

    def test_checks_multiple_funnels(self) -> None:
        """Test detection across multiple funnels."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {"funnel_id": "funnel-a", "funnel_step": "awareness"},
                        {"funnel_id": "funnel-a", "funnel_step": "action"},
                        {"funnel_id": "funnel-b", "funnel_step": "awareness"},
                        {"funnel_id": "funnel-b", "funnel_step": "interest"},
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 2  # Both funnels incomplete

        funnel_ids = [issue.message.split("'")[1] for issue in issues]
        assert "funnel-a" in funnel_ids
        assert "funnel-b" in funnel_ids

    def test_checks_nested_sections(self) -> None:
        """Test rule checks nested sections for funnel references."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "page_id": "landing",
                    "funnel_id": "main",
                    "funnel_step": "awareness",  # Top level
                    "sections": [
                        {"funnel_id": "main", "funnel_step": "interest"},  # Nested
                        {"funnel_id": "main", "funnel_step": "decision"},
                        {"funnel_id": "main", "funnel_step": "action"},
                    ],
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0  # All steps found across levels

    def test_ignores_pages_without_funnel_id(self) -> None:
        """Test rule ignores sections without funnel_id."""
        rule = IncompleteFunnelStepsRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {"funnel_step": "awareness"},  # Has step but no funnel_id
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0


class TestFunnelWithoutConversionGoalRule:
    """Test FunnelWithoutConversionGoalRule."""

    def test_rule_attributes(self) -> None:
        """Test rule has correct attributes."""
        rule = FunnelWithoutConversionGoalRule()

        assert rule.rule_id == "FUNNEL002"
        assert rule.category == CATEGORY_FUNNELS
        assert rule.description == "Detect funnels without clear conversion goal"

    def test_no_issues_when_no_funnels(self) -> None:
        """Test rule returns no issues for pages without funnels."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {"home": {"page_id": "home"}},
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_action_has_cta(self) -> None:
        """Test no issues when action step has CTA."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            "cta": {"text": "Sign Up", "href": "/signup"},
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_no_issues_when_action_has_form(self) -> None:
        """Test no issues when action step has form."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            "form": {"fields": ["email", "password"]},
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_action_without_cta(self) -> None:
        """Test detection of action step without CTA."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            # No CTA or form
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1

        issue = issues[0]
        assert issue.severity == SEVERITY_SUGGESTION
        assert issue.category == CATEGORY_FUNNELS
        assert issue.rule_id == "FUNNEL002"
        assert "saas" in issue.message
        assert "conversion" in issue.message.lower() or "cta" in issue.message.lower()

    def test_detects_form_type_section(self) -> None:
        """Test detection recognizes form type sections."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            "type": "form",  # Form type
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0  # Form detected

    def test_detects_conversion_keywords(self) -> None:
        """Test detection recognizes conversion keywords."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            "title": "Sign Up Now",  # Contains "signup" keyword
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0  # Keyword detected

    def test_checks_cta_array(self) -> None:
        """Test rule handles CTA as array."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            "cta": [{"text": "Buy Now"}, {"text": "Learn More"}],
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0  # CTA array detected

    def test_ignores_empty_cta_array(self) -> None:
        """Test rule detects issue when CTA array is empty."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "action",
                            "cta": [],  # Empty array
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1  # Empty CTA array is not a conversion goal

    def test_checks_multiple_funnels(self) -> None:
        """Test detection across multiple funnels."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "funnel-a",
                            "funnel_step": "action",
                            "cta": {"text": "Sign Up"},
                        },
                        {
                            "funnel_id": "funnel-b",
                            "funnel_step": "action",
                            # No CTA
                        },
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 1
        assert "funnel-b" in issues[0].message

    def test_ignores_non_action_steps(self) -> None:
        """Test rule only checks action steps."""
        rule = FunnelWithoutConversionGoalRule()

        config_data = {
            "pages": {
                "landing": {
                    "sections": [
                        {
                            "funnel_id": "saas",
                            "funnel_step": "awareness",
                            # No CTA in awareness step - that's OK
                        }
                    ]
                }
            }
        }

        issues = rule.check(config_data)
        assert len(issues) == 0

    def test_detects_conversion_keywords_variations(self) -> None:
        """Test detection of various conversion-related keywords."""
        rule = FunnelWithoutConversionGoalRule()

        keywords = ["signup", "purchase", "buy", "contact", "subscribe", "register"]

        for keyword in keywords:
            config_data = {
                "pages": {
                    "landing": {
                        "sections": [
                            {
                                "funnel_id": "test",
                                "funnel_step": "action",
                                "description": f"Please {keyword} for updates",
                            }
                        ]
                    }
                }
            }

            issues = rule.check(config_data)
            assert len(issues) == 0, f"Keyword '{keyword}' should be detected"
