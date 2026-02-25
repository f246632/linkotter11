#!/usr/bin/env python3
"""
MCP Synchronization Generator

Automatically discovers all Pydantic models from config_models/ and generates:
1. JSON schemas for all models
2. Example config files showing all options
3. Complete model catalog for MCP

This ensures MCP is always aware of the latest model structure.

Usage:
    poetry run python -m src_py.mcp_server.sync_generator

Output:
    .mcp/schemas/           - JSON schemas for all models
    .mcp/examples/          - Example config files
    .mcp/catalog.json       - Complete model catalog
    .mcp/schema-catalog.json - Complete Schema.org catalog
"""

import importlib
import inspect
import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel

# Import schema catalog scanner
from editor.backend.schema_catalog_scanner import SchemaTypeCatalog
from src_py.logging_config import get_logger

logger = get_logger(__name__)


class MCPSyncGenerator:
    """Generates all MCP synchronization data from Pydantic models.

    This class discovers all Pydantic models from the config_models/ package, generates
    JSON schemas and example configurations, and creates comprehensive catalogs for MCP
    consumption. It ensures the MCP server is always synchronized with the latest model
    structure without manual intervention.

    The generator produces:
    - JSON schemas for all models (.mcp/schemas/*.json)
    - Example configurations (.mcp/examples/*.json)
    - Model catalog (.mcp/catalog.json)
    - Schema.org type catalog (.mcp/schema-catalog.json)

    Example:
        generator = MCPSyncGenerator()
        generator.run()

        # Or with custom output directory:
        generator = MCPSyncGenerator(output_dir=Path("custom/.mcp"))
        generator.run()
    """

    def __init__(self, output_dir: Path | None = None):
        """Initialize the sync generator.

        Args:
            output_dir: Output directory for generated files (default: .mcp/)
        """
        self.output_dir = output_dir or Path(".mcp")
        self.schemas_dir = self.output_dir / "schemas"
        self.examples_dir = self.output_dir / "examples"

        self.discovered_models: dict[str, type[BaseModel]] = {}
        self.generated_schemas: dict[str, dict[str, Any]] = {}

    def discover_all_models(self) -> dict[str, type[BaseModel]]:
        """Recursively discover all Pydantic models from config_models/.

        Returns:
            Dictionary mapping model names to model classes
        """
        logger.info("Discovering Pydantic models...")

        models: dict[str, type[BaseModel]] = {}

        # Modules to scan
        modules_to_scan = [
            "src_py.config_models",
            "src_py.config_models.common",
            "src_py.config_models.site",
            "src_py.config_models.page",
            "src_py.config_models.collections",
            "src_py.config_models.sections",
            "src_py.config_models.sections.base",
            "src_py.config_models.sections.core",
            "src_py.config_models.sections.content",
            "src_py.config_models.sections.engagement",
            "src_py.config_models.sections.commerce",
            "src_py.config_models.sections.navigation",
            "src_py.config_models.sections.recommendations",
            "src_py.config_models.sections.schema_rich",
            "src_py.config_models.sections.venue",
        ]

        for module_name in modules_to_scan:
            try:
                module = importlib.import_module(module_name)

                # Find all Pydantic models in this module
                for name, obj in inspect.getmembers(module):
                    if (
                        inspect.isclass(obj)
                        and issubclass(obj, BaseModel)
                        and obj is not BaseModel
                        and obj.__module__ == module_name  # Only models defined in this module
                    ):
                        models[name] = obj
                        logger.debug("Found model: %s", name)

            except ImportError as e:
                logger.warning("Could not import %s: %s", module_name, e)
                continue

        logger.info("Discovered %d Pydantic models", len(models))
        self.discovered_models = models
        return models

    def generate_json_schemas(self) -> dict[str, dict[str, Any]]:
        """Generate JSON schemas for all discovered models.

        Returns:
            Dictionary mapping model names to JSON schemas
        """
        logger.info("Generating JSON schemas...")

        schemas = {}
        for name, model_class in self.discovered_models.items():
            try:
                schema = model_class.model_json_schema()
                schemas[name] = schema
                logger.debug("Generated schema: %s", name)
            except Exception as e:
                logger.error("Failed to generate schema for %s: %s", name, e)

        self.generated_schemas = schemas
        logger.info("Generated %d JSON schemas", len(schemas))
        return schemas

    def generate_example_config(
        self, model_name: str, model_class: type[BaseModel]
    ) -> dict[str, Any]:
        """Generate an example config showing all available fields.

        Args:
            model_name: Name of the model
            model_class: Pydantic model class

        Returns:
            Example configuration dictionary
        """
        schema = model_class.model_json_schema()
        properties = schema.get("properties", {})
        required_fields = set(schema.get("required", []))

        example = {}

        for field_name, field_info in properties.items():
            field_type = field_info.get("type")
            field_format = field_info.get("format")
            field_enum = field_info.get("enum")
            field_description = field_info.get("description", "")

            # Generate example value based on type
            if field_enum:
                # Use first enum value
                example_value = field_enum[0]
            elif field_type == "string":
                if field_format == "uri":
                    example_value = "https://example.com"
                elif field_format == "email":
                    example_value = "user@example.com"
                else:
                    example_value = f"example_{field_name}"
            elif field_type == "integer":
                example_value = 1
            elif field_type == "number":
                example_value = 1.0
            elif field_type == "boolean":
                example_value = True
            elif field_type == "array":
                example_value = []
            elif field_type == "object":
                example_value = {}
            else:
                example_value = None

            # Add comment for optional fields
            if field_name not in required_fields:
                example[f"# {field_name}"] = f"(optional) {field_description}"

            example[field_name] = example_value

        return example

    def write_schemas_to_disk(self) -> None:
        """Write all JSON schemas to .mcp/schemas/"""
        logger.info("Writing schemas to disk...")

        self.schemas_dir.mkdir(parents=True, exist_ok=True)

        for name, schema in self.generated_schemas.items():
            schema_file = self.schemas_dir / f"{name}.json"
            with open(schema_file, "w") as f:
                json.dump(schema, f, indent=2)
            logger.debug("Wrote schema file: %s", schema_file)

        logger.info("Wrote %d schema files", len(self.generated_schemas))

    def write_examples_to_disk(self) -> None:
        """Write example config files to .mcp/examples/"""
        logger.info("Writing example configs to disk...")

        self.examples_dir.mkdir(parents=True, exist_ok=True)

        # Generate examples for key models
        key_models = [
            "SiteConfigModel",
            "PageConfigFileStructure",
            "CollectionConfigModel",
            "HeroSectionContentModel",
            "FeatureGridSectionContentModel",
            "TestimonialSliderSectionContentModel",
            "PricingTiersSectionContentModel",
            "TeamShowcaseSectionContentModel",
        ]

        for model_name in key_models:
            if model_name in self.discovered_models:
                model_class = self.discovered_models[model_name]
                example = self.generate_example_config(model_name, model_class)

                example_file = self.examples_dir / f"{model_name}.json"
                with open(example_file, "w") as f:
                    json.dump(example, f, indent=2)
                logger.debug("Wrote example file: %s", example_file)

        logger.info("Wrote example configs")

    def generate_catalog(self) -> dict[str, Any]:
        """Generate complete model catalog.

        Returns:
            Catalog dictionary with metadata about all models
        """
        logger.info("Generating model catalog...")

        catalog: dict[str, Any] = {
            "version": "1.0.0",
            "generated_at": None,  # Will be set when writing
            "total_models": len(self.discovered_models),
            "models": {},
            "categories": {
                "site": [],
                "page": [],
                "section": [],
                "collection": [],
                "common": [],
            },
        }

        for name, model_class in self.discovered_models.items():
            schema = self.generated_schemas.get(name, {})

            # Categorize model
            category = "common"
            if "Site" in name:
                category = "site"
            elif "Page" in name:
                category = "page"
            elif "Section" in name or "Feature" in name or "Testimonial" in name:
                category = "section"
            elif "Collection" in name or "Blog" in name or "Author" in name:
                category = "collection"

            # Type-safe access to nested dicts
            models_dict = catalog["models"]
            if not isinstance(models_dict, dict):
                raise TypeError(
                    f"Expected catalog['models'] to be dict, got {type(models_dict).__name__}"
                )
            models_dict[name] = {
                "category": category,
                "description": schema.get("description", ""),
                "required_fields": schema.get("required", []),
                "total_fields": len(schema.get("properties", {})),
            }

            categories_dict = catalog["categories"]
            if not isinstance(categories_dict, dict):
                raise TypeError(
                    f"Expected catalog['categories'] to be dict, got {type(categories_dict).__name__}"
                )
            category_list = categories_dict[category]
            if not isinstance(category_list, list):
                raise TypeError(
                    f"Expected catalog['categories']['{category}'] to be list, got {type(category_list).__name__}"
                )
            category_list.append(name)

        logger.info("Generated catalog with %d models", len(self.discovered_models))
        return catalog

    def write_catalog_to_disk(self, catalog: dict[str, Any]) -> None:
        """Write catalog to .mcp/catalog.json"""
        logger.info("Writing catalog to disk...")

        from datetime import datetime

        catalog["generated_at"] = datetime.now().isoformat()

        catalog_file = self.output_dir / "catalog.json"
        with open(catalog_file, "w") as f:
            json.dump(catalog, f, indent=2)

        logger.debug("Wrote catalog file: %s", catalog_file)

    def generate_schema_org_catalog(self) -> dict[str, Any]:
        """Generate complete Schema.org catalog using the scanner.

        Returns:
            Schema.org catalog dictionary with:
            - all_types: List of all schema type names
            - categories: Types grouped by category
            - inference_mappings: Keyword mappings for AI inference
            - catalog_details: Full details for each type
        """
        logger.info("Generating Schema.org catalog...")

        scanner = SchemaTypeCatalog()

        # Get all types
        all_types = scanner.get_all_types()

        # Get summary with categories
        summary = scanner.get_catalog_summary()

        # Get catalog details (full info for each type)
        catalog_details = scanner.catalog

        # Extract inference mappings from the infer_type_from_description method
        # We'll include common keywords and their mappings
        inference_mappings = {
            # Food & Dining
            "restaurant": ["Restaurant", "FoodEstablishment"],
            "cafe": ["FoodEstablishment", "LocalBusiness"],
            "bakery": ["FoodEstablishment", "LocalBusiness"],
            "bar": ["FoodEstablishment", "EntertainmentBusiness"],
            # Lodging
            "hotel": ["Hotel", "LocalBusiness"],
            "motel": ["Hotel", "LocalBusiness"],
            # Retail
            "store": ["Store", "LocalBusiness"],
            "shop": ["Store", "LocalBusiness"],
            # Health & Medical
            "hospital": ["Hospital", "MedicalOrganization"],
            "clinic": ["MedicalOrganization", "LocalBusiness"],
            "dentist": ["Dentist", "MedicalOrganization"],
            "doctor": ["Physician", "MedicalOrganization"],
            # Professional Services
            "lawyer": ["ProfessionalService", "LocalBusiness"],
            "attorney": ["ProfessionalService", "LocalBusiness"],
            "accountant": ["ProfessionalService", "LocalBusiness"],
            # Automotive
            "mechanic": ["AutomotiveBusiness", "LocalBusiness"],
            "car repair": ["AutomotiveBusiness", "LocalBusiness"],
            # Entertainment
            "museum": ["Museum", "TouristAttraction"],
            "theater": ["EntertainmentBusiness", "LocalBusiness"],
            "cinema": ["EntertainmentBusiness", "LocalBusiness"],
            # Real Estate
            "real estate": ["RealEstateAgent", "LocalBusiness"],
            # Beauty
            "salon": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "spa": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "barber": ["HealthAndBeautyBusiness", "LocalBusiness"],
        }

        catalog = {
            "total_types": len(all_types),
            "all_types": all_types,
            "categories": summary.get("categories", {}),
            "inference_mappings": inference_mappings,
            "catalog_details": catalog_details,
        }

        logger.info("Generated Schema.org catalog with %d types", len(all_types))
        return catalog

    def write_schema_org_catalog_to_disk(self, catalog: dict[str, Any]) -> None:
        """Write Schema.org catalog to .mcp/schema-catalog.json"""
        logger.info("Writing Schema.org catalog to disk...")

        catalog_file = self.output_dir / "schema-catalog.json"
        with open(catalog_file, "w") as f:
            json.dump(catalog, f, indent=2)

        logger.debug("Wrote Schema.org catalog file: %s", catalog_file)

    def run(self) -> None:
        """Run the complete sync generation process."""
        logger.info("=" * 60)
        logger.info("MCP SYNCHRONIZATION GENERATOR")
        logger.info("=" * 60)

        # Clean output directory
        if self.output_dir.exists():
            import shutil

            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: Discover all models
        self.discover_all_models()

        # Step 2: Generate JSON schemas
        self.generate_json_schemas()

        # Step 3: Write schemas to disk
        self.write_schemas_to_disk()

        # Step 4: Write example configs to disk
        self.write_examples_to_disk()

        # Step 5: Generate and write catalog
        catalog = self.generate_catalog()
        self.write_catalog_to_disk(catalog)

        # Step 6: Generate and write Schema.org catalog
        schema_org_catalog = self.generate_schema_org_catalog()
        self.write_schema_org_catalog_to_disk(schema_org_catalog)

        logger.info("=" * 60)
        logger.info("MCP SYNCHRONIZATION COMPLETE")
        logger.info("=" * 60)
        logger.info("Generated files:")
        logger.info("  %s/ - %d JSON schemas", self.schemas_dir, len(self.generated_schemas))
        logger.info("  %s/ - Example config files", self.examples_dir)
        logger.info("  %s/catalog.json - Model catalog", self.output_dir)
        logger.info("  %s/schema-catalog.json - Schema.org catalog", self.output_dir)
        logger.info("MCP server will automatically use these generated files.")


def main() -> None:
    """Main entry point for the MCP synchronization generator.

    Creates an MCPSyncGenerator instance and runs the complete synchronization process.
    This discovers all Pydantic models, generates schemas and examples, and writes them
    to the .mcp/ directory for MCP server consumption.

    Typically invoked via: poetry run python -m src_py.mcp_server.sync_generator
    """
    generator = MCPSyncGenerator()
    generator.run()


if __name__ == "__main__":
    main()
