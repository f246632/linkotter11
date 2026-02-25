import logging
from typing import Any

from src_py.config_models import (
    NavbarCTAOverrideItem,
    NavLinkItemConfig,
    SiteConfigModel,
)

from .utils import Colors  # For colored output

logger = logging.getLogger(__name__)


def collect_all_referenced_page_ids(site_config: SiteConfigModel) -> set[str]:
    """
    Collects all unique page_ids referenced anywhere in site_config
    (nav links, global CTAs, CTA overrides).
    """
    referenced_ids: set[str] = set()

    # 1. From global_nav_links
    if site_config.global_nav_links:  # Check if it exists and is not None
        for lang_code, nav_items_for_lang in site_config.global_nav_links.items():
            for (
                nav_key,
                nav_entry,
            ) in nav_items_for_lang.items():  # nav_key IS the page_id if nav_entry is str
                if isinstance(nav_entry, str):
                    # If nav_entry is a string, it's the display text.
                    # The key (nav_key) is the page_id.
                    referenced_ids.add(nav_key)
                elif isinstance(nav_entry, NavLinkItemConfig):
                    referenced_ids.add(nav_entry.page_id)  # Explicit page_id
                    if nav_entry.cta_overrides:
                        for (
                            cta_pos,
                            cta_override_conf,
                        ) in nav_entry.cta_overrides.items():  # Loop variable is cta_override_conf
                            # Use cta_override_conf consistently here
                            if (
                                isinstance(cta_override_conf, NavbarCTAOverrideItem)
                                and cta_override_conf.type == "page_id"
                            ):
                                referenced_ids.add(cta_override_conf.value)
                # else: Pydantic model for NavLinkEntry already validates the type

    # 2. From global navbar_ctas
    if site_config.navbar_ctas:  # Check if it exists and is not None
        for cta_pos, cta_conf in site_config.navbar_ctas.items():
            # cta_conf is GlobalNavbarCTAConfig
            if cta_conf.type == "page_id":
                referenced_ids.add(cta_conf.value)

    return referenced_ids


def validate_page_id_linkage(
    site_config: SiteConfigModel,
    # Set of page_ids from actual page config files
    discovered_page_ids: set[str],
    # Main script's actionable_items dict to update
    actionable_items: dict[str, Any],
    # Returns True if linkage is considered "OK" (no critical errors like missing refs)
) -> bool:
    logger.info(
        f"\n--- Validating Page ID Linkage ({
            Colors.BOLD
        }site_config vs discovered pages{Colors.ENDC}) ---"
    )
    linkage_ok_for_critical_errors = True  # Tracks if critical errors were found

    referenced_ids = collect_all_referenced_page_ids(site_config)
    logger.info(
        f"  Page IDs referenced in site_config (nav, CTAs): {
            sorted(list(referenced_ids)) if referenced_ids else 'None'
        }"
    )
    logger.info(
        f"  Page IDs discovered from actual page config files: {
            sorted(list(discovered_page_ids)) if discovered_page_ids else 'None'
        }"
    )

    # Rule 1: Referenced page_ids must exist as discovered pages
    missing_pages_for_refs = referenced_ids - discovered_page_ids
    if missing_pages_for_refs:
        linkage_ok_for_critical_errors = False  # This is an error condition
        for page_id in missing_pages_for_refs:
            msg = f"Page ID '{
                page_id
            }' is referenced in site_config (nav/CTAs) but no corresponding page configuration file was found or is structurally valid."
            logger.error(f"ACTION: CREATE PAGE CONFIG: {msg}")
            actionable_items["create_page_config"].add(page_id)  # Add to set
    else:
        logger.info(
            f"  {Colors.GREEN}SUCCESS:{
                Colors.ENDC
            } All page_ids referenced in site_config exist as page configurations."
        )

    # Rule 2: Discovered pages should ideally be linked (warning if not)
    unlinked_pages = discovered_page_ids - referenced_ids
    if unlinked_pages:
        for page_id in unlinked_pages:
            msg = f"Page ID '{
                page_id
            }' exists as a page configuration file but is not referenced in site_config (nav/CTAs). It might be an orphan page."
            logger.warning(f"  INFO (Potential Orphan): {msg}")
    else:
        logger.info("  INFO: All discovered page configurations are referenced in site_config.")

    return linkage_ok_for_critical_errors
