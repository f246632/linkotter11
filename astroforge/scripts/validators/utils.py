"""
Utility functions for AstroForge validators.

Python 3.14.2 features:
- Modern type hints (str | None, dict[K, V])
- pathlib.Path for file operations
- F-string formatting
"""
import logging
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

# Import ALL specific section content models that are VALUES in SECTION_TYPE_MAP.
from src_py.config_models import (  # Uses re-exports from src_py/config_models/__init__.py
    CallToActionBannerSectionContentModel,
    ContactDetailsSectionContentModel,
    ContactFormSectionContentModel,
    FAQSectionContentModel,
    FeatureGridSectionContentModel,
    HeroSectionContentModel,
    MapEmbedSectionContentModel,
    PageHeaderSectionContentModel,
    RichTextContentSectionContentModel,
    TeamShowcaseSectionContentModel,
    TestimonialSliderSectionContentModel,
)

# Re-export Colors from validation_logger (canonical location)
from .validation_logger import Colors

logger = logging.getLogger(__name__)

# ============================================================================
# YAML File Loading
# ============================================================================


def load_yaml_file(file_path: str | Path) -> dict | None:
    """
    Load and parse a YAML file.

    Args:
        file_path: Path to the YAML file (string or Path object)

    Returns:
        Parsed YAML data as dictionary, or None if loading fails
    """
    path = Path(file_path)

    if not path.exists():
        logger.error(f"File not found: {path}")
        return None

    try:
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as e:
        logger.error(f"YAML parsing error in {path}: {e}")
        return None
    except Exception as e:
        logger.error(f"Could not read file {path}: {e}")
        return None


# ============================================================================
# Validation Error Formatting
# ============================================================================


def print_pydantic_validation_errors(e: ValidationError, file_path_context: str) -> None:
    """
    Print formatted Pydantic validation errors.

    Args:
        e: ValidationError from Pydantic
        file_path_context: Context string for the file being validated
    """
    logger.error(f"--- Validation Errors for {Colors.BOLD}{file_path_context}{Colors.ENDC} ---")

    for error in e.errors():
        loc_parts = [str(item) for item in error["loc"]]
        loc_str = " -> ".join(loc_parts)

        logger.error(f"  Field Path: {Colors.CYAN}{loc_str}{Colors.ENDC}")
        logger.error(f"  Error Type: {error['type']}")
        logger.error(f"  Message:    {error['msg']}")

        # Be more selective about printing the 'input' (problematic value)
        input_value = error.get("input")
        error_type = error.get("type", "")

        if "missing" in error_type.lower():
            field_name = loc_parts[-1] if loc_parts else "UNKNOWN"
            logger.error(f"  Context:    Field '{field_name}' is missing from its parent.")
        else:
            log_value = str(input_value)
            if len(log_value) > 150:
                log_value = f"{log_value[:147]}..."
            logger.error(f"  Input Value Snippet: {log_value}")

        logger.error("-" * 20)


# ============================================================================
# Section Type Mapping
# ============================================================================

# Map section types to Pydantic content models and Astro component filenames (kebab-case)
SECTION_TYPE_MAP: dict[str, dict[str, Any]] = {
    "hero": {"model": HeroSectionContentModel, "astro_component": "hero-section.astro"},
    "faq": {"model": FAQSectionContentModel, "astro_component": "faq-section.astro"},
    "feature_grid": {
        "model": FeatureGridSectionContentModel,
        "astro_component": "feature-grid.astro",
    },
    "testimonial_slider": {
        "model": TestimonialSliderSectionContentModel,
        "astro_component": "testimonial-slider.astro",
    },
    "call_to_action_banner": {
        "model": CallToActionBannerSectionContentModel,
        "astro_component": "call-to-action-banner.astro",
    },
    "page_header": {
        "model": PageHeaderSectionContentModel,
        "astro_component": "page-header.astro",
    },
    "rich_text_content": {
        "model": RichTextContentSectionContentModel,
        "astro_component": "rich-text-content.astro",
    },
    "team_showcase": {
        "model": TeamShowcaseSectionContentModel,
        "astro_component": "team-showcase.astro",
    },
    "contact_form": {
        "model": ContactFormSectionContentModel,
        "astro_component": "contact-form.astro",
    },
    "contact_details": {
        "model": ContactDetailsSectionContentModel,
        "astro_component": "contact-details.astro",
    },
    "map_embed": {
        "model": MapEmbedSectionContentModel,
        "astro_component": "map-embed.astro",
    },
    # If a section type uses dict[str, Any] for content:
    # "generic_block": {"model": dict[str, Any], "astro_component": "generic-block.astro"},
}
