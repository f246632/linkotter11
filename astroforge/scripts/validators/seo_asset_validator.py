import logging
import os
from typing import Any  # Added List, Optional
from urllib.parse import urlparse

from src_py.config_models import (
    PageConfigFileStructure,
    PageLangContentModel,
    SiteConfigModel,
)

from .utils import Colors

logger = logging.getLogger(__name__)


def validate_global_seo_settings(
    site_config: SiteConfigModel,
    # No change needed here from previous version
    actionable_items: dict[str, set[str]],
) -> bool:
    # ... (Function content as in the last "complete and correct" version for this file)
    logger.info("\n--- Validating Global SEO & Social Settings (in site_config.yaml) ---")
    all_good = True
    logger.info("  Checking Social Profiles...")
    defined_social = []
    possible_social = [
        "twitter_username",
        "facebook_page_url",
        "instagram_username",
        "linkedin_company_url",
        "github_organization_url",
        "youtube_channel_url",
        "pinterest_url",
    ]
    if site_config.social_profiles:
        for profile_key in possible_social:
            if getattr(site_config.social_profiles, profile_key, None):
                defined_social.append(profile_key)
            else:
                logger.info(
                    f"    INFO: Social profile '{
                            profile_key}' not defined."
                )
        if not defined_social:
            logger.warning("    No social profiles defined in site_config.social_profiles.")
        else:
            logger.info(f"    Defined social profiles: {defined_social}")
    else:
        logger.warning("  social_profiles block not defined in site_config.")
    if not site_config.default_og_locale:
        logger.warning("  INFO: `default_og_locale` not set. Consider adding (e.g., 'en_US').")
    else:
        logger.info(f"  Default OG Locale: {site_config.default_og_locale}")
    for lang_model in site_config.languages:
        if not lang_model.og_locale:
            logger.warning(
                f"  INFO: Lang '{
                    lang_model.code
                }' missing `og_locale`. Falls back to default."
            )
    return all_good


def _construct_conventional_image_path_and_details(  # Renamed and expanded
    page_id: str,
    lang_code: str,
    default_lang_code: str,
    image_type_suffix: str,
    image_file_extension: str,
    image_label: str,  # e.g., "Open Graph Image"
    expected_dims: str | None = None,  # e.g., "1200x630"
    og_image_base_path_in_public: str = "og-images",
) -> dict[str, str]:
    """Constructs conventional image path relative to public and returns details."""
    lang_part = ""
    if lang_code != default_lang_code:
        lang_part = f"_{lang_code}"

    safe_page_id = page_id.replace("_", "-")

    # Path relative to where user places images (e.g., public/og-images/)
    relative_to_public_og_images = (
        f"{safe_page_id}{lang_part}{image_type_suffix}.{image_file_extension}"
    )
    # Full path relative to the 'public' directory for logging and action items
    actionable_path = os.path.join(
        "public", og_image_base_path_in_public, relative_to_public_og_images
    )

    return {
        "actionable_path": actionable_path,
        "label": image_label,
        "expected_dims": expected_dims or "N/A",
        "extension": image_file_extension,
    }


def validate_page_seo_and_assets(
    page_id: str,
    page_structure: PageConfigFileStructure,
    lang_code: str,
    lang_content: PageLangContentModel,
    site_config: SiteConfigModel,
    public_asset_root_dir: str,
    # This is the main actionable_items dict
    actionable_items: dict[str, set[str]],
) -> bool:
    logger.info(
        f"  -- Validating SEO & Assets for Page '{Colors.BOLD}{page_id}{
            Colors.ENDC}', Lang '{Colors.CYAN}{lang_code}{Colors.ENDC}' --"
    )
    if lang_content.seo:
        logger.info(f"    Page Title: {lang_content.seo.title}")
        # Only log description if it's short, or just confirm presence
        desc_snippet = (
            lang_content.seo.meta_description[:70] + "..."
            if lang_content.seo.meta_description and len(lang_content.seo.meta_description) > 70
            else lang_content.seo.meta_description
        )
        logger.info(
            f"    Meta Desc:  {
                    desc_snippet if desc_snippet else '(Not set)'}"
        )

    else:
        # This error should ideally be caught by PageLangContentModel validation if 'seo' is mandatory.
        # However, if 'seo' itself is optional in PageLangContentModel, this check is valid.
        # Assuming 'seo' is mandatory in PageLangContentModel based on previous errors.
        # This path might not be hit if PageLangContentModel validation fails first.
        logger.error(
            f"    CRITICAL: 'seo' block missing for page '{
                page_id}', lang '{lang_code}'. Cannot validate SEO details."
        )
        # Actionable item for this would be added by PageLangContentModel validation
        return False

    lang_is_ok = True  # For this specific language's SEO/assets
    seo_data = lang_content.seo  # We know seo_data exists if we passed the check above

    # ... (fallback logging for og_title, og_description, twitter_title, twitter_description as before) ...
    if not seo_data.og_title:
        logger.info("    INFO: `og_title` not set. Will fallback to main title.")
    if not seo_data.og_description:
        logger.info("    INFO: `og_description` not set. Will fallback to meta_description.")
    if not seo_data.twitter_title:
        logger.info("    INFO: `twitter_title` not set. Will fallback.")
    if not seo_data.twitter_description:
        logger.info("    INFO: `twitter_description` not set. Will fallback.")

    if not seo_data.keywords:
        logger.info("    INFO: `keywords` array is empty/missing.")
    # Log page-level tags only once
    if lang_code == site_config.languages[0].code:
        if not page_structure.tags:
            logger.info("    INFO: Page-level `tags` array is empty/missing.")
        else:
            logger.info(f"    Page-level Tags: {page_structure.tags}")

    logger.info("    Checking conventional image assets...")
    og_image_sub_dir = "og-images"
    default_lang_code = site_config.languages[0].code

    image_details_to_check: list[dict[str, Any]] = []
    # ... (populating image_details_to_check using _construct_conventional_image_path_and_details as before)
    if seo_data.has_og_image:
        image_details_to_check.append(
            _construct_conventional_image_path_and_details(
                page_id,
                lang_code,
                default_lang_code,
                "-og",
                seo_data.image_file_extension,
                "Open Graph Image",
                "1200x630",
                og_image_sub_dir,
            )
        )
    if seo_data.has_twitter_large_image:
        image_details_to_check.append(
            _construct_conventional_image_path_and_details(
                page_id,
                lang_code,
                default_lang_code,
                "-twitter-large",
                seo_data.image_file_extension,
                "Twitter Large Image",
                "1200x600 (approx 2:1)",
                og_image_sub_dir,
            )
        )
    if seo_data.has_twitter_summary_image:
        image_details_to_check.append(
            _construct_conventional_image_path_and_details(
                page_id,
                lang_code,
                default_lang_code,
                "-twitter-summary",
                seo_data.image_file_extension,
                "Twitter Summary Image",
                "800x800 (approx 1:1)",
                og_image_sub_dir,
            )
        )

    missing_conventional_images_details_for_log = []
    for img_details in image_details_to_check:
        full_expected_path = os.path.join(
            public_asset_root_dir,
            img_details["actionable_path"].replace("public/", "", 1),
        )
        if not os.path.exists(full_expected_path):
            missing_conventional_images_details_for_log.append(
                f"{img_details['label']}: {Colors.BOLD}{img_details['actionable_path']}{
                    Colors.ENDC} (Dims: {img_details['expected_dims']}, Ext: .{img_details['extension']})"
            )
            lang_is_ok = False
        else:
            logger.info(
                f"    {Colors.GREEN}FOUND:{Colors.ENDC} Conventional {
                    img_details['label']}: {img_details['actionable_path']}"
            )

    if missing_conventional_images_details_for_log:
        # Create one actionable item for this page-language combo listing all missing images
        action_summary = f"Page '{
            page_id}' ({lang_code}): Missing conventional images:"
        for detail in missing_conventional_images_details_for_log:
            action_summary += f"\n      - {detail}"
        logger.error(
            f"    ACTION: CREATE IMAGE(S): Details below for page '{
                page_id}' ({lang_code})."
        )  # General error
        # Log details individually for clarity in detailed log but summarize for actionable_items
        for detail in missing_conventional_images_details_for_log:
            logger.error(
                f"      - {detail.replace(Colors.BOLD,
                                          '').replace(Colors.ENDC, '')}"
            )  # Log without color for file

        # Add a single, more structured item to the main actionable_items
        actionable_items["create_component"].add(
            action_summary
        )  # Using "create_component" for assets for now

    # Check images from override lists (logic as before)
    if seo_data.og_images_override:
        logger.info("    Checking og_images_override...")
        for img_obj in seo_data.og_images_override:
            parsed_url = urlparse(str(img_obj.url))
            if not parsed_url.scheme and not parsed_url.netloc:
                local_img_path = os.path.join(public_asset_root_dir, parsed_url.path.lstrip("/"))
                actionable_override_path = os.path.join("public", parsed_url.path.lstrip("/"))
                if not os.path.exists(local_img_path):
                    msg = f"Page '{page_id}' ({lang_code}): Overridden OG image '{Colors.BOLD}{
                        actionable_override_path}{Colors.ENDC}' not found."
                    logger.error(f"    ACTION: FIX/ADD ASSET: {msg}")
                    actionable_items["fix"].add(
                        f"Page '{page_id}', Lang '{lang_code}': Missing override image '{
                            actionable_override_path}'"
                    )
                    lang_is_ok = False
                else:
                    logger.info(
                        f"    {Colors.GREEN}FOUND (override):{Colors.ENDC} {
                            actionable_override_path} (Alt: {img_obj.alt[:30]}...)"
                    )
            else:
                logger.info(
                    f"    INFO (override): External OG Image URL: {
                        img_obj.url} (Alt: {img_obj.alt[:30]}...)"
                )

    return lang_is_ok
