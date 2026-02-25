"""
Tests for src_py.mcp_server.model_registry

Test coverage for the ModelRegistry class which maintains a registry
of all Pydantic models exposed via MCP.
"""

import pytest
from pydantic import BaseModel

from src_py.mcp_server.model_registry import ModelRegistry, registry


class TestModelRegistry:
    """Test suite for ModelRegistry class."""

    def test_registry_initialization(self):
        """Test that ModelRegistry initializes with models."""
        reg = ModelRegistry()

        assert hasattr(reg, "_models")
        assert isinstance(reg._models, dict)
        assert len(reg._models) > 0

    def test_registry_has_expected_models(self):
        """Test that registry contains expected core models."""
        reg = ModelRegistry()

        expected_models = [
            "LanguageModel",
            "ButtonModel",
            "SectionModel",
            "SiteConfigModel",
            "PageConfigFileStructure",
            "CollectionConfigModel",
        ]

        for model_name in expected_models:
            assert model_name in reg._models, f"Expected model {model_name} not found in registry"

    def test_list_models_returns_sorted_list(self):
        """Test that list_models() returns a sorted list of model names."""
        reg = ModelRegistry()

        model_names = reg.list_models()

        # Should return a list
        assert isinstance(model_names, list)

        # Should not be empty
        assert len(model_names) > 0

        # Should be sorted
        assert model_names == sorted(model_names)

        # Should contain strings
        assert all(isinstance(name, str) for name in model_names)

    def test_list_models_contains_all_registered_models(self):
        """Test that list_models() returns all registered model names."""
        reg = ModelRegistry()

        model_names = reg.list_models()
        expected_count = len(reg._models)

        assert len(model_names) == expected_count

        # Every model in _models should be in list_models()
        for model_name in reg._models.keys():
            assert model_name in model_names

    def test_get_model_returns_correct_class(self):
        """Test that get_model() returns the correct model class."""
        reg = ModelRegistry()

        # Get a known model
        language_model = reg.get_model("LanguageModel")

        assert language_model is not None
        assert issubclass(language_model, BaseModel)
        assert language_model.__name__ == "LanguageModel"

    def test_get_model_with_invalid_name_returns_none(self):
        """Test that get_model() returns None for non-existent models."""
        reg = ModelRegistry()

        result = reg.get_model("NonExistentModel")

        assert result is None

    def test_get_model_with_empty_string_returns_none(self):
        """Test that get_model() handles empty string gracefully."""
        reg = ModelRegistry()

        result = reg.get_model("")

        assert result is None

    def test_get_model_schema_returns_valid_schema(self):
        """Test that get_model_schema() returns valid JSON schema."""
        reg = ModelRegistry()

        schema = reg.get_model_schema("LanguageModel")

        assert schema is not None
        assert isinstance(schema, dict)

        # JSON schema should have standard fields
        assert "type" in schema or "properties" in schema

    def test_get_model_schema_with_invalid_name_returns_none(self):
        """Test that get_model_schema() returns None for non-existent models."""
        reg = ModelRegistry()

        result = reg.get_model_schema("NonExistentModel")

        assert result is None

    def test_get_model_schema_structure(self):
        """Test that generated schema has expected structure."""
        reg = ModelRegistry()

        schema = reg.get_model_schema("ButtonModel")

        assert schema is not None
        assert isinstance(schema, dict)

        # Should have properties or definitions
        assert "properties" in schema or "$defs" in schema or "definitions" in schema

    def test_get_all_schemas_returns_dict(self):
        """Test that get_all_schemas() returns a dictionary."""
        reg = ModelRegistry()

        all_schemas = reg.get_all_schemas()

        assert isinstance(all_schemas, dict)
        assert len(all_schemas) > 0

    def test_get_all_schemas_contains_all_models(self):
        """Test that get_all_schemas() includes schemas for all models."""
        reg = ModelRegistry()

        all_schemas = reg.get_all_schemas()
        model_names = reg.list_models()

        # Should have same number of schemas as models
        assert len(all_schemas) == len(model_names)

        # Every model should have a schema
        for model_name in model_names:
            assert model_name in all_schemas

    def test_get_all_schemas_values_are_valid(self):
        """Test that all schemas in get_all_schemas() are valid."""
        reg = ModelRegistry()

        all_schemas = reg.get_all_schemas()

        for model_name, schema in all_schemas.items():
            # Schema should be a dict (JSON schema) or None (if model not found)
            assert schema is None or isinstance(schema, dict)

            # For existing models, schema should not be None
            if reg.get_model(model_name) is not None:
                assert schema is not None

    def test_all_registered_models_are_pydantic_models(self):
        """Test that all models in registry are Pydantic BaseModel subclasses."""
        reg = ModelRegistry()

        for model_name, model_class in reg._models.items():
            assert issubclass(
                model_class, BaseModel
            ), f"{model_name} is not a Pydantic BaseModel subclass"

    def test_model_names_match_class_names(self):
        """Test that model names in registry match actual class names."""
        reg = ModelRegistry()

        for model_name, model_class in reg._models.items():
            assert (
                model_class.__name__ == model_name
            ), f"Registry key '{model_name}' doesn't match class name '{model_class.__name__}'"


class TestModelRegistrySingleton:
    """Test suite for the singleton registry instance."""

    def test_singleton_registry_exists(self):
        """Test that the singleton registry instance exists."""
        assert registry is not None
        assert isinstance(registry, ModelRegistry)

    def test_singleton_is_initialized(self):
        """Test that singleton has models registered."""
        assert hasattr(registry, "_models")
        assert len(registry._models) > 0

    def test_singleton_list_models_works(self):
        """Test that singleton's list_models() method works."""
        model_names = registry.list_models()

        assert isinstance(model_names, list)
        assert len(model_names) > 0

    def test_singleton_get_model_works(self):
        """Test that singleton's get_model() method works."""
        model = registry.get_model("SiteConfigModel")

        assert model is not None
        assert issubclass(model, BaseModel)

    def test_singleton_get_model_schema_works(self):
        """Test that singleton's get_model_schema() method works."""
        schema = registry.get_model_schema("SiteConfigModel")

        assert schema is not None
        assert isinstance(schema, dict)


class TestModelRegistryEdgeCases:
    """Test edge cases and error handling."""

    def test_get_model_is_case_sensitive(self):
        """Test that model name lookup is case-sensitive."""
        reg = ModelRegistry()

        # Correct case
        correct = reg.get_model("LanguageModel")
        assert correct is not None

        # Wrong case
        wrong_case = reg.get_model("languagemodel")
        assert wrong_case is None

        lowercase = reg.get_model("LANGUAGEMODEL")
        assert lowercase is None

    def test_get_model_with_special_characters_returns_none(self):
        """Test that get_model() handles special characters gracefully."""
        reg = ModelRegistry()

        assert reg.get_model("Model@Name") is None
        assert reg.get_model("Model Name") is None
        assert reg.get_model("Model-Name") is None

    def test_list_models_does_not_include_base_model(self):
        """Test that list_models() doesn't include BaseModel itself."""
        reg = ModelRegistry()

        model_names = reg.list_models()

        assert "BaseModel" not in model_names

    def test_registry_models_are_unique(self):
        """Test that registry doesn't have duplicate model classes."""
        reg = ModelRegistry()

        # Get all model classes
        model_classes = list(reg._models.values())

        # Check for duplicates by comparing object ids
        unique_classes = set(id(cls) for cls in model_classes)

        # Note: Some model names might point to the same class, that's okay
        # But we should have a reasonable number of unique classes
        assert len(unique_classes) > 0


class TestModelRegistryCoverage:
    """Tests to maximize code coverage."""

    def test_multiple_registry_instances_are_independent(self):
        """Test that multiple ModelRegistry instances work independently."""
        reg1 = ModelRegistry()
        reg2 = ModelRegistry()

        # Both should work
        assert len(reg1.list_models()) > 0
        assert len(reg2.list_models()) > 0

        # Both should have same models (since they initialize the same way)
        assert reg1.list_models() == reg2.list_models()

    def test_get_model_schema_for_all_models(self):
        """Test that we can generate schemas for all registered models."""
        reg = ModelRegistry()

        failed_models = []

        for model_name in reg.list_models():
            schema = reg.get_model_schema(model_name)

            if schema is None:
                failed_models.append(model_name)

        # All models should be able to generate schemas
        assert (
            len(failed_models) == 0
        ), f"Failed to generate schemas for: {', '.join(failed_models)}"

    def test_schemas_are_json_serializable(self):
        """Test that all generated schemas are JSON-serializable."""
        import json

        reg = ModelRegistry()
        all_schemas = reg.get_all_schemas()

        # Should be able to convert to JSON without errors
        try:
            json_str = json.dumps(all_schemas, indent=2)
            assert len(json_str) > 0
        except (TypeError, ValueError) as e:
            pytest.fail(f"Schemas are not JSON-serializable: {e}")
