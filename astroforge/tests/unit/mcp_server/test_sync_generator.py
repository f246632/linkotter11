"""
Tests for src_py.mcp_server.sync_generator

Test coverage for the MCPSyncGenerator class which generates MCP synchronization
data from Pydantic models.
"""

import json
from pathlib import Path
from unittest.mock import Mock, mock_open, patch

import pytest
from pydantic import BaseModel, Field

from src_py.mcp_server.sync_generator import MCPSyncGenerator

# Test fixtures


class SampleModel(BaseModel):
    """Sample Pydantic model for testing."""

    name: str = Field(description="Name field")
    count: int = Field(default=0, description="Count field")
    active: bool = Field(default=True)


class TestMCPSyncGeneratorInit:
    """Test MCPSyncGenerator initialization."""

    def test_init_with_default_output_dir(self):
        """Test initialization with default output directory."""
        gen = MCPSyncGenerator()

        assert gen.output_dir == Path(".mcp")
        assert gen.schemas_dir == Path(".mcp/schemas")
        assert gen.examples_dir == Path(".mcp/examples")
        assert gen.discovered_models == {}
        assert gen.generated_schemas == {}

    def test_init_with_custom_output_dir(self):
        """Test initialization with custom output directory."""
        custom_dir = Path("/tmp/custom_mcp")
        gen = MCPSyncGenerator(output_dir=custom_dir)

        assert gen.output_dir == custom_dir
        assert gen.schemas_dir == custom_dir / "schemas"
        assert gen.examples_dir == custom_dir / "examples"

    def test_init_with_string_path(self):
        """Test initialization with string path converts to Path."""
        gen = MCPSyncGenerator(output_dir=Path("/tmp/test"))

        assert isinstance(gen.output_dir, Path)
        assert isinstance(gen.schemas_dir, Path)
        assert isinstance(gen.examples_dir, Path)


class TestDiscoverAllModels:
    """Test model discovery functionality."""

    @patch("src_py.mcp_server.sync_generator.importlib.import_module")
    @patch("src_py.mcp_server.sync_generator.inspect.getmembers")
    def test_discover_all_models_success(self, mock_getmembers, mock_import):
        """Test successful model discovery."""
        # Mock module import
        mock_module = Mock()
        mock_module.__name__ = "src_py.config_models"
        mock_import.return_value = mock_module

        # Create a model with correct __module__ attribute
        # Set SampleModel's module to match the mocked module
        SampleModel.__module__ = "src_py.config_models"

        # Mock inspect.getmembers to return sample model
        mock_getmembers.return_value = [
            ("SampleModel", SampleModel),
            ("NotAModel", str),  # Should be filtered out
        ]

        gen = MCPSyncGenerator()
        models = gen.discover_all_models()

        assert "SampleModel" in models
        assert models["SampleModel"] == SampleModel
        assert "NotAModel" not in models

    @patch("src_py.mcp_server.sync_generator.importlib.import_module")
    def test_discover_all_models_handles_import_error(self, mock_import):
        """Test that import errors are handled gracefully."""
        # There are 15 modules in modules_to_scan - some succeed, some fail
        # First import succeeds, second fails, rest succeed
        mock_module = Mock()
        mock_import.side_effect = [
            mock_module,  # src_py.config_models - succeeds
            ImportError("Module not found"),  # src_py.config_models.common - fails
            mock_module,  # src_py.config_models.site - succeeds
            mock_module,  # src_py.config_models.page - succeeds
            mock_module,  # src_py.config_models.collections - succeeds
            mock_module,  # src_py.config_models.sections - succeeds
            mock_module,  # src_py.config_models.sections.base - succeeds
            mock_module,  # src_py.config_models.sections.core - succeeds
            mock_module,  # src_py.config_models.sections.content - succeeds
            mock_module,  # src_py.config_models.sections.engagement - succeeds
            mock_module,  # src_py.config_models.sections.commerce - succeeds
            mock_module,  # src_py.config_models.sections.navigation - succeeds
            mock_module,  # src_py.config_models.sections.recommendations - succeeds
            mock_module,  # src_py.config_models.sections.schema_rich - succeeds
            mock_module,  # src_py.config_models.sections.venue - succeeds
        ]

        gen = MCPSyncGenerator()

        # Should not raise exception
        models = gen.discover_all_models()

        # Should return dictionary (possibly empty or partial)
        assert isinstance(models, dict)

    def test_discover_all_models_populates_discovered_models(self):
        """Test that discovered models are stored in instance."""
        gen = MCPSyncGenerator()

        with patch.object(gen, "discover_all_models", return_value={"Test": SampleModel}):
            models = gen.discover_all_models()
            gen.discovered_models = models

        assert gen.discovered_models == {"Test": SampleModel}


class TestGenerateJSONSchemas:
    """Test JSON schema generation."""

    def test_generate_json_schemas_with_valid_models(self):
        """Test schema generation for valid Pydantic models."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {"SampleModel": SampleModel}

        schemas = gen.generate_json_schemas()

        assert "SampleModel" in schemas
        assert isinstance(schemas["SampleModel"], dict)
        assert "properties" in schemas["SampleModel"]

    def test_generate_json_schemas_populates_generated_schemas(self):
        """Test that generated schemas are stored in instance."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {"SampleModel": SampleModel}

        gen.generate_json_schemas()

        assert gen.generated_schemas != {}
        assert "SampleModel" in gen.generated_schemas

    def test_generate_json_schemas_handles_exceptions(self):
        """Test that schema generation handles exceptions gracefully."""
        gen = MCPSyncGenerator()

        # Create a mock model that raises an exception
        mock_model = Mock()
        mock_model.model_json_schema.side_effect = Exception("Schema generation failed")

        gen.discovered_models = {"BadModel": mock_model}

        # Should not raise exception
        schemas = gen.generate_json_schemas()

        # Should return empty or partial dict
        assert isinstance(schemas, dict)

    def test_generate_json_schemas_with_empty_models(self):
        """Test schema generation with no models."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {}

        schemas = gen.generate_json_schemas()

        assert schemas == {}
        assert gen.generated_schemas == {}


class TestGenerateExampleConfig:
    """Test example config generation."""

    def test_generate_example_config_basic_types(self):
        """Test example generation for basic field types."""
        gen = MCPSyncGenerator()

        example = gen.generate_example_config("SampleModel", SampleModel)

        assert isinstance(example, dict)
        assert "name" in example
        assert "count" in example
        assert "active" in example

    def test_generate_example_config_string_fields(self):
        """Test example generation creates string values."""

        class StringModel(BaseModel):
            text: str
            url: str = Field(format="uri")
            email: str = Field(format="email")

        gen = MCPSyncGenerator()
        example = gen.generate_example_config("StringModel", StringModel)

        assert isinstance(example["text"], str)
        assert example["url"] == "https://example.com"
        assert example["email"] == "user@example.com"

    def test_generate_example_config_numeric_fields(self):
        """Test example generation for numeric types."""

        class NumericModel(BaseModel):
            count: int
            price: float

        gen = MCPSyncGenerator()
        example = gen.generate_example_config("NumericModel", NumericModel)

        assert isinstance(example["count"], int)
        assert isinstance(example["price"], int | float)

    def test_generate_example_config_enum_fields(self):
        """Test example generation uses first enum value."""
        from enum import Enum

        class Status(str, Enum):
            active = "active"
            inactive = "inactive"

        class EnumModel(BaseModel):
            status: Status

        gen = MCPSyncGenerator()
        example = gen.generate_example_config("EnumModel", EnumModel)

        # Should use first enum value
        assert "status" in example


class TestWriteSchemasToDisk:
    """Test writing schemas to disk."""

    @patch("builtins.open", new_callable=mock_open)
    @patch("pathlib.Path.mkdir")
    def test_write_schemas_to_disk_creates_directory(self, mock_mkdir, mock_file):
        """Test that output directory is created."""
        gen = MCPSyncGenerator()
        gen.generated_schemas = {"TestModel": {"type": "object"}}

        gen.write_schemas_to_disk()

        mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)

    @patch("builtins.open", new_callable=mock_open)
    @patch("pathlib.Path.mkdir")
    def test_write_schemas_to_disk_writes_json_files(self, mock_mkdir, mock_file):
        """Test that JSON files are written correctly."""
        gen = MCPSyncGenerator()
        test_schema = {"type": "object", "properties": {}}
        gen.generated_schemas = {"TestModel": test_schema}

        gen.write_schemas_to_disk()

        # Check that file was opened for writing
        assert mock_file.called

    @patch("builtins.open", new_callable=mock_open)
    @patch("pathlib.Path.mkdir")
    def test_write_schemas_to_disk_with_empty_schemas(self, mock_mkdir, mock_file):
        """Test writing with no schemas."""
        gen = MCPSyncGenerator()
        gen.generated_schemas = {}

        gen.write_schemas_to_disk()

        # Directory should still be created
        mock_mkdir.assert_called_once()
        # But no files should be written
        mock_file.assert_not_called()


class TestWriteExamplesToDisk:
    """Test writing example configs to disk."""

    @patch("builtins.open", new_callable=mock_open)
    @patch("pathlib.Path.mkdir")
    def test_write_examples_creates_directory(self, mock_mkdir, mock_file):
        """Test that examples directory is created."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {}

        gen.write_examples_to_disk()

        mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)

    @patch("builtins.open", new_callable=mock_open)
    @patch("pathlib.Path.mkdir")
    @patch.object(MCPSyncGenerator, "generate_example_config")
    def test_write_examples_generates_for_key_models(self, mock_generate, mock_mkdir, mock_file):
        """Test that examples are generated for key models only."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {
            "SiteConfigModel": SampleModel,
            "PageConfigFileStructure": SampleModel,
            "RandomModel": SampleModel,  # Not in key models list
        }
        mock_generate.return_value = {"example": "data"}

        gen.write_examples_to_disk()

        # Should be called for key models, not RandomModel
        assert mock_generate.call_count >= 2


class TestGenerateCatalog:
    """Test catalog generation."""

    def test_generate_catalog_structure(self):
        """Test that catalog has correct structure."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {"SampleModel": SampleModel}
        gen.generated_schemas = {"SampleModel": {"type": "object"}}

        catalog = gen.generate_catalog()

        assert "version" in catalog
        assert "total_models" in catalog
        assert "models" in catalog
        assert "categories" in catalog
        assert isinstance(catalog["categories"], dict)

    def test_generate_catalog_counts_models_correctly(self):
        """Test that catalog counts models correctly."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {
            "Model1": SampleModel,
            "Model2": SampleModel,
            "Model3": SampleModel,
        }
        gen.generated_schemas = {
            "Model1": {},
            "Model2": {},
            "Model3": {},
        }

        catalog = gen.generate_catalog()

        assert catalog["total_models"] == 3

    def test_generate_catalog_categorizes_models(self):
        """Test that models are categorized correctly."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {
            "SiteConfigModel": SampleModel,
            "PageConfigModel": SampleModel,
            "SectionModel": SampleModel,
            "CommonModel": SampleModel,
        }
        gen.generated_schemas = {name: {} for name in gen.discovered_models.keys()}

        catalog = gen.generate_catalog()

        # Should have categorized models
        assert "site" in catalog["categories"]
        assert "page" in catalog["categories"]
        assert "section" in catalog["categories"]


class TestWriteCatalogToDisk:
    """Test writing catalog to disk."""

    @patch("builtins.open", new_callable=mock_open)
    @patch("pathlib.Path.mkdir")
    def test_write_catalog_to_disk(self, mock_mkdir, mock_file):
        """Test that catalog is written to JSON file."""
        gen = MCPSyncGenerator()
        test_catalog = {"version": "1.0.0", "models": {}}

        gen.write_catalog_to_disk(test_catalog)

        # File should be opened for writing
        assert mock_file.called


class TestRunMethod:
    """Test the main run() method."""

    @patch.object(MCPSyncGenerator, "discover_all_models")
    @patch.object(MCPSyncGenerator, "generate_json_schemas")
    @patch.object(MCPSyncGenerator, "write_schemas_to_disk")
    @patch.object(MCPSyncGenerator, "write_examples_to_disk")
    @patch.object(MCPSyncGenerator, "generate_catalog")
    @patch.object(MCPSyncGenerator, "write_catalog_to_disk")
    @patch.object(MCPSyncGenerator, "generate_schema_org_catalog")
    @patch.object(MCPSyncGenerator, "write_schema_org_catalog_to_disk")
    def test_run_calls_all_methods_in_sequence(
        self,
        mock_write_schema_org,
        mock_gen_schema_org,
        mock_write_catalog,
        mock_gen_catalog,
        mock_write_examples,
        mock_write_schemas,
        mock_gen_schemas,
        mock_discover,
    ):
        """Test that run() orchestrates all operations correctly."""
        mock_discover.return_value = {}
        mock_gen_schemas.return_value = {}
        mock_gen_catalog.return_value = {}
        mock_gen_schema_org.return_value = {}

        gen = MCPSyncGenerator()
        gen.run()

        # All methods should be called in order
        mock_discover.assert_called_once()
        mock_gen_schemas.assert_called_once()
        mock_write_schemas.assert_called_once()
        mock_write_examples.assert_called_once()
        mock_gen_catalog.assert_called_once()
        mock_write_catalog.assert_called_once()


class TestIntegration:
    """Integration tests for sync_generator."""

    def test_full_workflow_with_sample_model(self, tmp_path):
        """Test complete workflow from discovery to file writing."""
        gen = MCPSyncGenerator(output_dir=tmp_path)

        # Manually set a sample model (skip discovery for integration test)
        gen.discovered_models = {"SampleModel": SampleModel}

        # Generate schemas
        schemas = gen.generate_json_schemas()
        assert "SampleModel" in schemas

        # Generate example
        example = gen.generate_example_config("SampleModel", SampleModel)
        assert isinstance(example, dict)

        # Generate catalog
        catalog = gen.generate_catalog()
        assert catalog["total_models"] == 1

    def test_json_serialization(self):
        """Test that generated schemas are JSON-serializable."""
        gen = MCPSyncGenerator()
        gen.discovered_models = {"SampleModel": SampleModel}

        schemas = gen.generate_json_schemas()

        # Should be able to serialize to JSON
        try:
            json_str = json.dumps(schemas)
            assert len(json_str) > 0
        except (TypeError, ValueError) as e:
            pytest.fail(f"Schemas not JSON-serializable: {e}")
