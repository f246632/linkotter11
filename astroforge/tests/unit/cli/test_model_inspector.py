"""Tests for MODEL Inspector CLI.

Comprehensive test coverage for:
- ModelLoader (loading .msgpack and .json files)
- ModelInspector (querying and inspecting MODELs)
- CLI commands (inspect, query, diff)

Created: 2026-02-11
Work Order: WO-030
Phase: D.4.2
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import msgpack
import pytest
from click.testing import CliRunner

from src_py.cli.model_inspector import (
    ModelInspector,
    ModelLoader,
    cli,
)
from src_py.model_builder.model_schema import (
    ModelMeta,
    ResolvedHead,
    ResolvedPage,
    ResolvedSection,
    ResolvedURL,
    WebsiteModel,
)


def create_test_model() -> WebsiteModel:
    """Create a minimal test MODEL."""
    return WebsiteModel(
        meta=ModelMeta(
            generated_at=datetime.now(UTC),
            generator_version="test-1.0",
            source_config="test",
            model_schema_version="1.0.0",
            languages=["en", "hr"],
            default_language="en",
        ),
        site={"brand": {"name": "Test Site"}},
        pages=[
            ResolvedPage(
                id="home",
                type="regular",
                url=ResolvedURL(
                    path={"en": "/", "hr": "/"},
                    canonical="https://example.com/",
                    hreflang=[
                        {"lang": "en", "url": "https://example.com/"},
                        {"lang": "hr", "url": "https://example.hr/"},
                    ],
                ),
                head=ResolvedHead(
                    title={"en": "Home", "hr": "Početna"},
                    jsonld={"@type": "WebPage", "@context": "https://schema.org"},
                    canonical="https://example.com/",
                    hreflang=[
                        {"lang": "en", "url": "https://example.com/"},
                        {"lang": "hr", "url": "https://example.hr/"},
                    ],
                    meta=[],
                ),
                sections=[
                    ResolvedSection(
                        type="hero",
                        data={"title": {"en": "Welcome", "hr": "Dobrodošli"}},
                    )
                ],
                breadcrumbs=[],
                navigation={},
            ),
            ResolvedPage(
                id="about",
                type="regular",
                url=ResolvedURL(
                    path={"en": "/about/", "hr": "/o-nama/"},
                    canonical="https://example.com/about/",
                    hreflang=[
                        {"lang": "en", "url": "https://example.com/about/"},
                        {"lang": "hr", "url": "https://example.hr/o-nama/"},
                    ],
                ),
                head=ResolvedHead(
                    title={"en": "About", "hr": "O nama"},
                    jsonld={"@type": "AboutPage", "@context": "https://schema.org"},
                    canonical="https://example.com/about/",
                    hreflang=[
                        {"lang": "en", "url": "https://example.com/about/"},
                        {"lang": "hr", "url": "https://example.hr/o-nama/"},
                    ],
                    meta=[],
                ),
                sections=[],
                breadcrumbs=[{"label": "Home", "url": "/"}],
                navigation={},
            ),
            ResolvedPage(
                id="blog",
                type="collection",
                url=ResolvedURL(
                    path={"en": "/blog/", "hr": "/blog/"},
                    canonical="https://example.com/blog/",
                    hreflang=[
                        {"lang": "en", "url": "https://example.com/blog/"},
                        {"lang": "hr", "url": "https://example.hr/blog/"},
                    ],
                ),
                head=ResolvedHead(
                    title={"en": "Blog", "hr": "Blog"},
                    jsonld={"@type": "CollectionPage", "@context": "https://schema.org"},
                    canonical="https://example.com/blog/",
                    hreflang=[
                        {"lang": "en", "url": "https://example.com/blog/"},
                        {"lang": "hr", "url": "https://example.hr/blog/"},
                    ],
                    meta=[],
                ),
                sections=[],
                breadcrumbs=[],
                navigation={},
                collection_items=[],  # Empty collection for testing
            ),
        ],
        global_data={},
    )


# ModelLoader Tests


def test_load_msgpack_file(tmp_path: Path) -> None:
    """Test loading MODEL from .msgpack file."""
    model = create_test_model()

    # Save as msgpack (use default=str to handle datetime objects)
    msgpack_file = tmp_path / "test.msgpack"
    with open(msgpack_file, "wb") as f:
        # Convert to dict first with default=str for datetime serialization
        model_dict = json.loads(json.dumps(model.model_dump(), default=str))
        f.write(msgpack.packb(model_dict, use_bin_type=True))

    # Load
    loaded = ModelLoader.load(msgpack_file)

    assert len(loaded.pages) == 3
    assert loaded.meta.generator_version == "test-1.0"


def test_load_json_file(tmp_path: Path) -> None:
    """Test loading MODEL from .json file."""
    model = create_test_model()

    # Save as JSON
    json_file = tmp_path / "test.json"
    with open(json_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    # Load
    loaded = ModelLoader.load(json_file)

    assert len(loaded.pages) == 3
    assert loaded.meta.generator_version == "test-1.0"


def test_load_unsupported_format(tmp_path: Path) -> None:
    """Test error handling for unsupported format."""
    invalid_file = tmp_path / "test.txt"
    invalid_file.write_text("not a model")

    with pytest.raises(ValueError, match="Unsupported file format"):
        ModelLoader.load(invalid_file)


def test_load_nonexistent_file() -> None:
    """Test error handling for non-existent file."""
    with pytest.raises(FileNotFoundError):
        ModelLoader.load(Path("/nonexistent/file.msgpack"))


def test_load_corrupted_file(tmp_path: Path) -> None:
    """Test error handling for corrupted file."""
    corrupted_file = tmp_path / "corrupted.msgpack"
    corrupted_file.write_bytes(b"corrupted data")

    with pytest.raises(Exception):
        ModelLoader.load(corrupted_file)


# ModelInspector Tests


@pytest.fixture
def inspector() -> ModelInspector:
    """Create ModelInspector with test MODEL."""
    return ModelInspector(create_test_model())


def test_get_page_exists(inspector: ModelInspector) -> None:
    """Test getting an existing page."""
    page = inspector.get_page("home")

    assert page is not None
    assert page.id == "home"
    assert page.type == "regular"


def test_get_page_not_exists(inspector: ModelInspector) -> None:
    """Test getting a non-existent page."""
    page = inspector.get_page("nonexistent")

    assert page is None


def test_list_pages(inspector: ModelInspector) -> None:
    """Test listing all pages."""
    pages = inspector.list_pages()

    assert len(pages) == 3
    assert pages[0]["id"] == "home"
    assert pages[0]["type"] == "regular"
    assert "en" in pages[0]["languages"]
    assert "hr" in pages[0]["languages"]


def test_get_schema_types(inspector: ModelInspector) -> None:
    """Test extracting Schema.org types."""
    types = inspector.get_schema_types()

    assert "WebPage" in types
    assert "AboutPage" in types
    assert "CollectionPage" in types
    assert len(types) == 3


def test_get_stats(inspector: ModelInspector) -> None:
    """Test MODEL statistics."""
    stats = inspector.get_stats()

    assert stats["total_pages"] == 3
    assert stats["languages"] == ["en", "hr"]
    assert stats["default_language"] == "en"
    assert stats["generator_version"] == "test-1.0"
    assert stats["page_types"]["regular"] == 2
    assert stats["page_types"]["collection"] == 1
    assert stats["total_sections"] == 1  # Only home page has a section


def test_get_page_detail(inspector: ModelInspector) -> None:
    """Test getting detailed page information."""
    page = inspector.get_page("home")
    assert page is not None

    detail = inspector.get_page_detail(page)

    assert detail["id"] == "home"
    assert detail["type"] == "regular"
    assert detail["urls"]["en"] == "/"
    assert detail["urls"]["hr"] == "/"
    assert detail["head"]["title"]["en"] == "Home"
    assert len(detail["sections"]) == 1


def test_query_by_type(inspector: ModelInspector) -> None:
    """Test querying pages by type."""
    results = inspector.query_pages("type=collection")

    assert len(results) == 1
    assert results[0].id == "blog"


def test_query_has_field(inspector: ModelInspector) -> None:
    """Test querying pages with specific field."""
    results = inspector.query_pages("has_breadcrumbs")

    # Only 'about' page has breadcrumbs
    assert len(results) == 1
    assert results[0].id == "about"


def test_query_by_language(inspector: ModelInspector) -> None:
    """Test querying pages by language."""
    results = inspector.query_pages("language=hr")

    # All 3 pages have Croatian
    assert len(results) == 3


def test_query_invalid_filter(inspector: ModelInspector) -> None:
    """Test querying with invalid filter returns empty."""
    results = inspector.query_pages("invalid_filter")

    assert len(results) == 0


# CLI Command Tests


def test_cli_inspect_default(tmp_path: Path) -> None:
    """Test inspect command with default options."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file)])

    assert result.exit_code == 0
    assert "Total Pages" in result.output
    assert "3" in result.output


def test_cli_inspect_specific_page(tmp_path: Path) -> None:
    """Test inspect command with specific page."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file), "--page", "home"])

    assert result.exit_code == 0
    assert "home" in result.output


def test_cli_inspect_page_not_found(tmp_path: Path) -> None:
    """Test inspect command with non-existent page."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file), "--page", "nonexistent"])

    assert result.exit_code == 1
    assert "not found" in result.output


def test_cli_inspect_list_pages(tmp_path: Path) -> None:
    """Test inspect command with --list-pages."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file), "--list-pages"])

    assert result.exit_code == 0
    assert "home" in result.output
    assert "about" in result.output
    assert "blog" in result.output


def test_cli_inspect_schema_types(tmp_path: Path) -> None:
    """Test inspect command with --schema-types."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file), "--schema-types"])

    assert result.exit_code == 0
    assert "WebPage" in result.output
    assert "AboutPage" in result.output


def test_cli_inspect_stats(tmp_path: Path) -> None:
    """Test inspect command with --stats."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file), "--stats"])

    assert result.exit_code == 0
    assert "Total Pages" in result.output or "total_pages" in result.output


def test_cli_inspect_json_format(tmp_path: Path) -> None:
    """Test inspect command with JSON output."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["inspect", str(model_file), "--format", "json"])

    assert result.exit_code == 0
    # Should be valid JSON
    parsed = json.loads(result.output)
    assert parsed["total_pages"] == 3


def test_cli_query_by_type(tmp_path: Path) -> None:
    """Test query command with type filter."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["query", str(model_file), "--filter", "type=collection"])

    assert result.exit_code == 0
    assert "blog" in result.output
    assert "1 pages" in result.output


def test_cli_query_json_format(tmp_path: Path) -> None:
    """Test query command with JSON output."""
    model = create_test_model()
    model_file = tmp_path / "test.json"
    with open(model_file, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["query", str(model_file), "--filter", "type=regular", "--format", "json"],
    )

    assert result.exit_code == 0
    parsed = json.loads(result.output)
    assert len(parsed) == 2  # home and about


def test_cli_diff_identical_models(tmp_path: Path) -> None:
    """Test diff command with identical MODELs."""
    model = create_test_model()

    # Save as two files
    file1 = tmp_path / "old.json"
    file2 = tmp_path / "new.json"
    with open(file1, "w") as f:
        json.dump(model.model_dump(), f, default=str)
    with open(file2, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["diff", str(file1), str(file2)])

    assert result.exit_code == 0
    assert "Unchanged: 3 pages" in result.output or "Total changes: 0" in result.output


def test_cli_diff_json_format(tmp_path: Path) -> None:
    """Test diff command with JSON output."""
    model = create_test_model()

    file1 = tmp_path / "old.json"
    file2 = tmp_path / "new.json"
    with open(file1, "w") as f:
        json.dump(model.model_dump(), f, default=str)
    with open(file2, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["diff", str(file1), str(file2), "--format", "json"])

    assert result.exit_code == 0
    parsed = json.loads(result.output)
    assert "summary" in parsed


def test_cli_diff_save_to_file(tmp_path: Path) -> None:
    """Test diff command with --output option."""
    model = create_test_model()

    file1 = tmp_path / "old.json"
    file2 = tmp_path / "new.json"
    output_file = tmp_path / "diff.txt"

    with open(file1, "w") as f:
        json.dump(model.model_dump(), f, default=str)
    with open(file2, "w") as f:
        json.dump(model.model_dump(), f, default=str)

    runner = CliRunner()
    result = runner.invoke(cli, ["diff", str(file1), str(file2), "--output", str(output_file)])

    assert result.exit_code == 0
    assert output_file.exists()
    assert "Diff saved to" in result.output
