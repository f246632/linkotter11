# src_py/mcp_server/model_registry.py
"""Registry for all Pydantic models exposed via MCP.

This module provides centralized access to all Pydantic models used in the
AstroForge configuration system. It enables MCP clients to discover available
models, retrieve their schemas, and validate configurations.

The registry includes models for:
- Common components (buttons, FAQ items, language configurations)
- Section content types (hero, features, testimonials, etc.)
- Page configurations (including collection pages)
- Site-level configurations (navbar, social profiles)
- Collection-specific models (blog posts, authors)

Union type aliases are explicitly excluded from the registry as they cannot
be instantiated directly and would cause errors when attempting to access
their schemas.

A module-level singleton instance 'registry' is provided for convenience and
should be used instead of creating new instances.

Attributes:
    registry: The singleton ModelRegistry instance used throughout the
        application for model lookups and schema generation.
"""

from typing import Any

from pydantic import BaseModel

# Import all models from config_models
from src_py.config_models import (
    # NOTE: NavLinkEntry is a Union type alias - excluded
    AstroConfigDefaultsModel,
    AuthorLangContentModel,
    AuthorModel,
    BlogPostLangContentModel,
    BlogPostModel,
    ButtonModel,
    CallToActionBannerSectionContentModel,
    # Collection models
    CollectionConfigModel,
    ContactDetailsSectionContentModel,
    ContactFormSectionContentModel,
    FAQItemModel,
    FAQSectionContentModel,
    FeatureGridSectionContentModel,
    FeatureModel,
    GlobalNavbarCTAConfig,
    # NOTE: SectionContentType is a Union type alias - excluded
    HeroSectionContentModel,
    # Common models
    LanguageModel,
    LeadMagnetSectionContentModel,
    MapEmbedSectionContentModel,
    NavbarCTAOverrideItem,
    # NOTE: CTAOverrideOption is a Union type alias - excluded
    NavLinkItemConfig,
    PageConfigFileStructure,
    PageHeaderSectionContentModel,
    # Page models
    PageLangContentModel,
    RelatedPagesSectionContentModel,
    RichTextContentSectionContentModel,
    # Section models
    SectionModel,
    # Site models
    SiteConfigModel,
    SocialProfilesModel,
    TeamMemberModel,
    TeamShowcaseSectionContentModel,
    TestimonialModel,
    TestimonialSliderSectionContentModel,
)


class ModelRegistry:
    """Registry of all Pydantic models available via MCP.

    Provides centralized access to model classes and their JSON schemas.
    Enables MCP clients to discover available models and retrieve their
    schemas for validation and documentation purposes.

    The registry maintains an internal dictionary mapping model names to
    their corresponding Pydantic BaseModel classes. This allows efficient
    lookup and schema generation on demand.

    Attributes:
        _models: Internal dictionary mapping model names (str) to model
            classes (Type[BaseModel]). Populated during initialization
            with all available configuration models.
    """

    def __init__(self) -> None:
        """Initialize the model registry with all available models.

        Populates the internal models dictionary with references to all
        Pydantic models used in the AstroForge configuration system.
        This includes common models, section content types, page models,
        site models, and collection-specific models.

        Union type aliases are explicitly excluded as they cannot be
        instantiated and would cause errors during schema generation.
        """
        self._models: dict[str, type[BaseModel]] = {
            # Common models
            "LanguageModel": LanguageModel,
            "ButtonModel": ButtonModel,
            "FAQItemModel": FAQItemModel,
            # Section models
            "SectionModel": SectionModel,
            # SectionContentType excluded - Union type alias
            "HeroSectionContentModel": HeroSectionContentModel,
            "FeatureGridSectionContentModel": FeatureGridSectionContentModel,
            "TestimonialSliderSectionContentModel": TestimonialSliderSectionContentModel,
            "CallToActionBannerSectionContentModel": CallToActionBannerSectionContentModel,
            "PageHeaderSectionContentModel": PageHeaderSectionContentModel,
            "RichTextContentSectionContentModel": RichTextContentSectionContentModel,
            "TeamShowcaseSectionContentModel": TeamShowcaseSectionContentModel,
            "ContactFormSectionContentModel": ContactFormSectionContentModel,
            "ContactDetailsSectionContentModel": ContactDetailsSectionContentModel,
            "MapEmbedSectionContentModel": MapEmbedSectionContentModel,
            "FAQSectionContentModel": FAQSectionContentModel,
            "FeatureModel": FeatureModel,
            "TestimonialModel": TestimonialModel,
            "TeamMemberModel": TeamMemberModel,
            "RelatedPagesSectionContentModel": RelatedPagesSectionContentModel,
            "LeadMagnetSectionContentModel": LeadMagnetSectionContentModel,
            # Page models
            "PageLangContentModel": PageLangContentModel,
            "PageConfigFileStructure": PageConfigFileStructure,
            # Site models
            "SiteConfigModel": SiteConfigModel,
            "GlobalNavbarCTAConfig": GlobalNavbarCTAConfig,
            "NavbarCTAOverrideItem": NavbarCTAOverrideItem,
            # CTAOverrideOption excluded - Union type alias
            "NavLinkItemConfig": NavLinkItemConfig,
            # NavLinkEntry excluded - Union type alias
            "AstroConfigDefaultsModel": AstroConfigDefaultsModel,
            "SocialProfilesModel": SocialProfilesModel,
            # Collection models
            "CollectionConfigModel": CollectionConfigModel,
            "BlogPostModel": BlogPostModel,
            "BlogPostLangContentModel": BlogPostLangContentModel,
            "AuthorModel": AuthorModel,
            "AuthorLangContentModel": AuthorLangContentModel,
        }

    def list_models(self) -> list[str]:
        """Return a sorted list of all available model names.

        Provides a simple way for MCP clients to discover what models are
        available in the registry without requiring direct access to the
        internal _models dictionary.

        Returns:
            A sorted list of model names as strings. Names correspond to
            the Pydantic model class names.

        Example:
            >>> names = registry.list_models()
            >>> print(names[:3])
            ['AstroConfigDefaultsModel', 'AuthorLangContentModel', ...]
        """
        return sorted(self._models.keys())

    def get_model(self, name: str) -> type[BaseModel] | None:
        """Get a model class by name.

        Retrieves the Pydantic model class for a given model name. This
        enables runtime access to model classes for instantiation,
        validation, and schema generation.

        Args:
            name: The name of the model to retrieve (e.g.,
                "SiteConfigModel", "PageConfigFileStructure"). Names are
                case-sensitive and must match exactly.

        Returns:
            The Pydantic BaseModel class if found, or None if the name
            does not correspond to any registered model.

        Example:
            >>> model_class = registry.get_model("SiteConfigModel")
            >>> if model_class:
            ...     instance = model_class(**config_data)
            ... else:
            ...     print("Model not found")
        """
        return self._models.get(name)

    def get_model_schema(self, name: str) -> dict[str, Any] | None:
        """Get the JSON schema for a model.

        Generates and returns the JSON schema representation of a model,
        which includes field definitions, types, descriptions, and
        validation constraints. This schema is useful for validation,
        documentation, and code generation.

        The schema is generated dynamically by Pydantic's model_json_schema()
        method, so it reflects the current model definition.

        Args:
            name: The name of the model to retrieve schema for (e.g.,
                "SiteConfigModel"). Names are case-sensitive.

        Returns:
            A dictionary containing the JSON schema in the JSON Schema
            format (Draft 7 / Draft 2020-12), or None if the model
            name is not found.

        Raises:
            Pydantic errors may be raised internally if the model has
            invalid field definitions.

        Example:
            >>> schema = registry.get_model_schema("SiteConfigModel")
            >>> if schema:
            ...     print(f"Required fields: {schema.get('required', [])}")
            ...     for prop, details in schema.get('properties', {}).items():
            ...         print(f"  {prop}: {details.get('type')}")
        """
        model_class = self.get_model(name)
        if model_class:
            return model_class.model_json_schema()
        return None

    def get_all_schemas(self) -> dict[str, dict[str, Any]]:
        """Get all model schemas as a dictionary.

        Retrieves JSON schemas for all registered models in a single call.
        Useful for bulk operations, documentation generation, and client
        initialization that requires knowledge of all available models.

        Only includes schemas for models that can be successfully resolved.
        If a model cannot be resolved, it is silently skipped.

        Returns:
            A dictionary mapping model names to their JSON schemas:
                {
                    "SiteConfigModel": {...schema...},
                    "PageConfigFileStructure": {...schema...},
                    ...
                }

        Example:
            >>> all_schemas = registry.get_all_schemas()
            >>> print(f"Total models: {len(all_schemas)}")
            >>> for model_name, schema in all_schemas.items():
            ...     field_count = len(schema.get('properties', {}))
            ...     print(f"{model_name}: {field_count} fields")
        """
        return {
            name: schema
            for name in self.list_models()
            if (schema := self.get_model_schema(name)) is not None
        }


# Singleton instance
registry = ModelRegistry()
