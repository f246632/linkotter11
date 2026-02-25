import logging
import os
from typing import Any  # Added Set

from pydantic import BaseModel, ValidationError

from src_py.config_models import (
    PageConfigFileStructure,
    PageLangContentModel,
    SiteConfigModel,
)

from .utils import (
    SECTION_TYPE_MAP,
    Colors,
    load_yaml_file,
    print_pydantic_validation_errors,
)

logger = logging.getLogger(__name__)


def _load_and_validate_page_structure(
    page_file_path: str,
) -> PageConfigFileStructure | None:
    """Helper to load and validate basic structure of a single page file."""
    yaml_data = load_yaml_file(page_file_path)
    if yaml_data is None:
        return None
    try:
        page_structure = PageConfigFileStructure.model_validate(yaml_data)
        return page_structure
    except ValidationError as e:
        logger.error(
            f"  Basic structure validation failed for {Colors.BOLD}{
                os.path.basename(page_file_path)
            }{Colors.ENDC}"
        )
        print_pydantic_validation_errors(e, os.path.basename(page_file_path))
        return None


def discover_and_validate_page_files(
    pages_dir: str,
) -> tuple[dict[str, PageConfigFileStructure], dict[str, dict[str, Any]]]:
    """
    Discovers all .yaml files in PAGES_DIR, validates their basic structure.
    Returns dicts of {page_id: PageConfigFileStructure} and {page_id: raw_yaml_data}.
    """
    logger.info(
        f"Discovering and validating page files in: {Colors.UNDERLINE}{pages_dir}{
            Colors.ENDC
        }"
    )
    discovered_pages_map: dict[str, PageConfigFileStructure] = {}
    raw_page_data_map: dict[str, dict[str, Any]] = {}

    if not os.path.isdir(pages_dir):
        logger.error(f"Pages directory not found: {pages_dir}")
        return discovered_pages_map, raw_page_data_map

    for filename in os.listdir(pages_dir):
        if filename.endswith((".yaml", ".yml")):
            page_file_path = os.path.join(pages_dir, filename)
            logger.info(f"  Processing file: {Colors.BOLD}{filename}{Colors.ENDC}")
            raw_yaml = load_yaml_file(page_file_path)
            if not raw_yaml:
                continue

            page_structure = _load_and_validate_page_structure(page_file_path)
            if page_structure:
                if page_structure.page_id in discovered_pages_map:
                    logger.warning(
                        f"  Duplicate page_id '{page_structure.page_id}' found in {
                            filename
                        }. Original in {
                            discovered_pages_map[page_structure.page_id]
                        }. This file will be ignored."
                    )
                    continue
                discovered_pages_map[page_structure.page_id] = page_structure
                raw_page_data_map[page_structure.page_id] = raw_yaml
                logger.info(
                    f"  {Colors.GREEN}SUCCESS:{
                        Colors.ENDC
                    } Basic structure valid for page_id '{page_structure.page_id}'."
                )
            else:
                logger.warning(
                    f"  Skipping {
                        filename
                    } for detailed content validation due to structural errors."
                )

    logger.info(
        f"Found and structurally validated {
            len(discovered_pages_map)
        } unique page configuration files."
    )
    return discovered_pages_map, raw_page_data_map


def _check_astro_component_template_exists(
    section_type: str,
    astro_components_template_dir: str,
    actionable_items_for_page: dict[str, set[str]],  # Value is Set[str]
):
    section_type_info = SECTION_TYPE_MAP.get(section_type)
    if not section_type_info or not section_type_info.get("astro_component"):
        logger.warning(
            f"    No Astro component defined in SECTION_TYPE_MAP for section type '{
                section_type
            }'. Cannot check template existence."
        )
        return

    component_filename = section_type_info["astro_component"]
    expected_template_filename = component_filename + ".j2"
    actionable_path = os.path.join(
        "templates_astro", "src", "components", expected_template_filename
    )
    full_component_path = os.path.join(astro_components_template_dir, expected_template_filename)

    if not os.path.exists(full_component_path):
        msg = f"Expected Astro component template '{Colors.BOLD}{actionable_path}{
            Colors.ENDC
        }' for section type '{section_type}' not found."
        logger.error(f"    ACTION: CREATE COMPONENT: {msg}")
        actionable_items_for_page["create_component"].add(actionable_path)  # Use .add()


def validate_page_language_content_and_log_details(
    page_id: str,
    page_structure: PageConfigFileStructure,
    raw_page_data: dict[str, Any],
    site_config: SiteConfigModel,
    astro_components_template_dir: str,
) -> tuple[bool, dict[str, set[str]]]:  # Return type uses Set[str]
    current_page_actionable: dict[str, set[str]] = {
        "fix": set(),
        "create_component": set(),
    }
    logger.info(
        f"\n--- Validating Content for Page: '{Colors.BOLD}{page_id}{
            Colors.ENDC
        }' (is_conversion: {page_structure.is_conversion_page}) ---"
    )
    page_overall_validity = True
    default_lang_code = site_config.languages[0].code

    default_lang_yaml_block = raw_page_data.get(default_lang_code)
    if not default_lang_yaml_block:
        msg = f"Default language ('{
            default_lang_code
        }') content block missing for page '{page_id}'."
        logger.error(f"ACTION: FIX: {msg}")
        current_page_actionable["fix"].add(f"Page '{page_id}': {msg}")  # Use .add()
        return False, current_page_actionable

    default_lang_content_model: PageLangContentModel | None = None
    try:
        logger.info(
            f"  Validating default language ('{Colors.CYAN}{default_lang_code}{
                Colors.ENDC
            }') content block..."
        )
        default_lang_content_model = PageLangContentModel.model_validate(default_lang_yaml_block)

        if not default_lang_content_model.seo:
            msg = f"Page '{page_id}', Lang '{default_lang_code}': 'seo' block is missing."
            logger.error(f"ACTION: FIX: {msg}")
            current_page_actionable["fix"].add(msg)  # Use .add()
            page_overall_validity = False
        else:  # seo block exists, check its contents
            if not default_lang_content_model.seo.title:
                msg = f"Page '{page_id}', Lang '{
                    default_lang_code
                }': seo.title is missing or empty."
                logger.error(f"ACTION: FIX: {msg}")
                current_page_actionable["fix"].add(msg)  # Use .add()
                page_overall_validity = False
            else:
                logger.info(f"    SEO Title: {default_lang_content_model.seo.title}")

            if not default_lang_content_model.seo.meta_description:
                msg = f"Page '{page_id}', Lang '{
                    default_lang_code
                }': seo.meta_description is missing or empty."
                logger.error(f"ACTION: FIX: {msg}")
                current_page_actionable["fix"].add(msg)  # Use .add()
                page_overall_validity = False
            # else: logger.info(f"    Meta Description: {default_lang_content_model.seo.meta_description}")

        is_default_homepage = (
            page_id == "home" and default_lang_code == site_config.languages[0].code
        )
        if not is_default_homepage and (
            default_lang_content_model and not default_lang_content_model.slug
        ):
            logger.warning(
                f"    Slug for default lang '{default_lang_code}' on page '{
                    page_id
                }' is not set (expected for non-homepage)."
            )

        if default_lang_content_model:  # Proceed only if base model parsed
            for i, section_instance in enumerate(default_lang_content_model.sections):
                logger.info(
                    f"    Section {i + 1}: ID='{section_instance.id}', Type='{
                        section_instance.type
                    }' (Lang: {default_lang_code})"
                )
                _check_astro_component_template_exists(
                    section_instance.type,
                    astro_components_template_dir,
                    current_page_actionable,
                )

                section_type_info = SECTION_TYPE_MAP.get(section_instance.type)
                parsed_content_from_section_model = section_instance.content

                if section_type_info:
                    expected_specific_content_model = section_type_info["model"]
                    astro_component_name = section_type_info["astro_component"]
                    logger.info(f"      EXPECTED ASTRO COMPONENT: {astro_component_name}")

                    if isinstance(parsed_content_from_section_model, BaseModel):
                        if isinstance(
                            parsed_content_from_section_model,
                            expected_specific_content_model,
                        ):
                            logger.info(
                                f"      COMPONENT PROPS (from Pydantic model {
                                    Colors.MAGENTA
                                }{parsed_content_from_section_model.__class__.__name__}{
                                    Colors.ENDC
                                }):"
                            )
                        else:
                            logger.warning(
                                f"      CONTENT MODEL TYPE NOTE for section type '{
                                    section_instance.type
                                }': Parsed as {
                                    parsed_content_from_section_model.__class__.__name__
                                }, SECTION_TYPE_MAP expects {
                                    expected_specific_content_model.__name__
                                    if expected_specific_content_model != dict[str, Any]
                                    else 'Dict[str,Any]'
                                }. Listing fields from actual model:"
                            )

                        for (
                            field_name,
                            field_info,
                        ) in parsed_content_from_section_model.model_fields.items():
                            field_value = getattr(parsed_content_from_section_model, field_name)
                            log_value = str(field_value)
                            if len(log_value) > 80:
                                log_value = log_value[:77] + "..."
                            logger.info(
                                f"        - {field_name}: (type: {field_info.annotation!r}, value: {log_value})"
                            )
                    elif (
                        isinstance(parsed_content_from_section_model, dict)
                        and expected_specific_content_model == dict[str, Any]
                    ):
                        logger.info(
                            f"      COMPONENT PROPS (raw dict, as defined in SECTION_TYPE_MAP): {
                                parsed_content_from_section_model
                            }"
                        )
                    else:
                        logger.warning(
                            f"      Content for section type '{
                                section_instance.type
                            }' (ID: {
                                section_instance.id
                            }) is not a recognized Pydantic model and not the expected Dict structure. Actual type: {
                                type(parsed_content_from_section_model)
                            }."
                        )
                        logger.debug(
                            f"      Problematic content for section '{
                                section_instance.id
                            }': {str(parsed_content_from_section_model)[:200]}"
                        )
                        msg = f"Page '{page_id}', Lang '{
                            default_lang_code
                        }', Section ID '{
                            section_instance.id
                        }': Unexpected content structure for type '{
                            section_instance.type
                        }'."
                        current_page_actionable["fix"].add(msg)  # Use .add()
                        page_overall_validity = False
                else:
                    logger.warning(
                        f"      No Astro component mapping or specific content model in SECTION_TYPE_MAP for section type '{
                            section_instance.type
                        }' (ID: {section_instance.id})."
                    )
                if section_instance.relevant_schemas:
                    logger.info(
                        f"      Relevant Schema.org types: {
                            section_instance.relevant_schemas
                        }"
                    )

    except ValidationError as e:
        msg = f"Validation failed for default language ('{
            default_lang_code
        }') content on page '{page_id}'."
        logger.error(f"ACTION: FIX: {msg}")
        error_details = "; ".join(
            [f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors()]
        )
        current_page_actionable["fix"].add(
            f"Page '{page_id}', lang '{default_lang_code}': {msg} Details: {
                error_details
            }"
        )  # Use .add()
        print_pydantic_validation_errors(e, f"{page_id}.yaml ({default_lang_code})")
        page_overall_validity = False  # Critical

    if default_lang_content_model is None and page_overall_validity:
        logger.critical(
            f"  Default language content model for '{
                page_id
            }' is None. Cannot validate translations."
        )
        return False, current_page_actionable

    # Validate other languages
    for lang_model_iter in site_config.languages[1:]:
        lang_code = lang_model_iter.code
        lang_yaml_block = raw_page_data.get(lang_code)
        logger.info(
            f"  Validating language ('{Colors.CYAN}{lang_code}{
                Colors.ENDC
            }') content block..."
        )
        if not lang_yaml_block:
            logger.info(
                f"    INFO: Content for '{lang_code}' not defined for page '{
                    page_id
                }'. Fallback will apply."
            )
            continue
        try:
            lang_content = PageLangContentModel.model_validate(lang_yaml_block)

            # or not lang_content.seo.title (if title is mandatory)
            if not lang_content.seo:
                msg = f"Page '{page_id}', Lang '{
                    lang_code
                }': 'seo' block is missing or incomplete."
                logger.error(f"ACTION: FIX: {msg}")
                current_page_actionable["fix"].add(msg)  # Use .add()
                page_overall_validity = False
            else:
                if not lang_content.seo.title:
                    msg = f"Page '{page_id}', Lang '{
                        lang_code
                    }': seo.title is missing or empty."
                    logger.error(f"ACTION: FIX: {msg}")
                    current_page_actionable["fix"].add(msg)  # Use .add()
                    page_overall_validity = False
                else:
                    logger.info(f"    Title (lang: {lang_code}): {lang_content.seo.title}")

            if page_id != "home" and (lang_content and not lang_content.slug):
                logger.warning(
                    f"    Slug for lang '{lang_code}' on page '{
                        page_id
                    }' is not set (expected for non-homepage)."
                )

            if lang_content:  # Proceed only if lang_content parsed
                for i, section_model_tr in enumerate(lang_content.sections):
                    logger.info(
                        f"    Section {i + 1} (Lang: {lang_code}): ID='{
                            section_model_tr.id
                        }', Type='{section_model_tr.type}'"
                    )
                    _check_astro_component_template_exists(
                        section_model_tr.type,
                        astro_components_template_dir,
                        current_page_actionable,
                    )
                    # Further detailed prop logging for translated sections can be added here if needed
        except ValidationError as e:
            msg = f"Validation failed for language ('{lang_code}') content on page '{
                page_id
            }'."
            logger.error(f"ACTION: FIX: {msg}")
            error_details = "; ".join(
                [f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors()]
            )
            current_page_actionable["fix"].add(
                f"Page '{page_id}', lang '{lang_code}': {msg} Details: {error_details}"
            )  # Use .add()
            print_pydantic_validation_errors(e, f"{page_id}.yaml ({lang_code})")
            page_overall_validity = False

    return page_overall_validity, current_page_actionable
