"""Unit tests for section resolution in ResolutionEngine.

Tests cover:
- Basic section resolution
- Reference resolution in sections
- Nested references in section content
- Array references in sections
- Multiple sections on a page
- Section-specific JSON-LD generation
- Empty sections list
- Missing sections attribute
"""

import pytest
from pydantic import BaseModel, Field

from src_py.config_models.page import PageConfigFileStructure
from src_py.config_models.site import SiteConfigModel
from src_py.model_builder.resolver import ResolutionEngine

# =============================================================================
# FIXTURES
# =============================================================================


@pytest.fixture
def site_config_basic() -> SiteConfigModel:
    """Create basic site config."""
    config_dict = {
        "project_name": "test-site",
        "site_domain": "https://example.com",
        "site_name": "Test Site",
        "author": "Test Author",
        "languages": [
            {"code": "en", "name": "English", "og_locale": "en_US"},
        ],
        "global_nav_links": {
            "en": {"home": "home"},
        },
        "astro_config_defaults": {"base_path": "/", "output_mode": "static"},
    }
    return SiteConfigModel.model_validate(config_dict)


@pytest.fixture
def author_page() -> PageConfigFileStructure:
    """Create author page to be referenced."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="john_doe")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="John Doe", meta_description="Author"),
        slug="john-doe",
    )

    return page


@pytest.fixture
def page_with_simple_sections() -> PageConfigFileStructure:
    """Create page with simple sections (no references)."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class SectionContent(BaseModel):
        title: str
        description: str

    class SimpleSection(BaseModel):
        type: str
        id: str
        content: SectionContent

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SimpleSection]

    page = PageConfigFileStructure(page_id="about")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="About", meta_description="About us"),
        slug="about",
        sections=[
            SimpleSection(
                type="hero",
                id="main-hero",
                content=SectionContent(
                    title="Welcome",
                    description="This is our website",
                ),
            ),
            SimpleSection(
                type="features",
                id="our-features",
                content=SectionContent(
                    title="Features",
                    description="What we offer",
                ),
            ),
        ],
    )

    return page


@pytest.fixture
def page_with_section_references() -> PageConfigFileStructure:
    """Create page with sections containing references."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class SectionContentWithRef(BaseModel):
        title: str
        author: str  # Reference to author page

    class SectionWithRef(BaseModel):
        type: str
        id: str
        content: SectionContentWithRef

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SectionWithRef]

    page = PageConfigFileStructure(page_id="blog_post")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Blog Post", meta_description="A post"),
        slug="blog-post",
        sections=[
            SectionWithRef(
                type="article",
                id="main-article",
                content=SectionContentWithRef(
                    title="My Article",
                    author="john_doe",  # Reference
                ),
            ),
        ],
    )

    return page


@pytest.fixture
def page_with_array_references() -> PageConfigFileStructure:
    """Create page with sections containing array references."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class SectionContentWithArrayRef(BaseModel):
        title: str
        related: list[str]  # Array of page IDs

    class SectionWithArrayRef(BaseModel):
        type: str
        id: str
        content: SectionContentWithArrayRef

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SectionWithArrayRef]

    page = PageConfigFileStructure(page_id="main_page")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Main Page", meta_description="Main"),
        slug="main",
        sections=[
            SectionWithArrayRef(
                type="related_posts",
                id="related",
                content=SectionContentWithArrayRef(
                    title="Related Posts",
                    related=["john_doe"],  # Array reference
                ),
            ),
        ],
    )

    return page


@pytest.fixture
def page_with_nested_references() -> PageConfigFileStructure:
    """Create page with nested references in sections."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class NestedContent(BaseModel):
        author: str  # Reference

    class SectionContentWithNested(BaseModel):
        title: str
        metadata: NestedContent

    class SectionWithNested(BaseModel):
        type: str
        id: str
        content: SectionContentWithNested

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SectionWithNested]

    page = PageConfigFileStructure(page_id="nested_page")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Nested", meta_description="Nested"),
        slug="nested",
        sections=[
            SectionWithNested(
                type="content",
                id="main-content",
                content=SectionContentWithNested(
                    title="Content",
                    metadata=NestedContent(author="john_doe"),
                ),
            ),
        ],
    )

    return page


@pytest.fixture
def page_with_relevant_schemas() -> PageConfigFileStructure:
    """Create page with sections that have relevant schemas."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class FAQContent(BaseModel):
        title: str
        questions: list[dict]

    class FAQSection(BaseModel):
        type: str
        id: str
        content: FAQContent
        relevant_schemas: list[str] = Field(default_factory=lambda: ["FAQPage"])

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[FAQSection]

    page = PageConfigFileStructure(page_id="faq_page")

    page.en = MinimalPageContent(
        seo=MinimalSEO(title="FAQ", meta_description="Questions"),
        slug="faq",
        sections=[
            FAQSection(
                type="faq",
                id="common-questions",
                content=FAQContent(
                    title="FAQ",
                    questions=[
                        {"q": "What?", "a": "This"},
                        {"q": "How?", "a": "That"},
                    ],
                ),
            ),
        ],
    )

    return page


# =============================================================================
# TESTS: BASIC SECTION RESOLUTION
# =============================================================================


def test_simple_section_resolution(
    site_config_basic: SiteConfigModel,
    page_with_simple_sections: PageConfigFileStructure,
) -> None:
    """Test basic section resolution without references."""
    engine = ResolutionEngine(site_config_basic, [page_with_simple_sections])
    sections = engine._resolve_sections(page_with_simple_sections)

    assert len(sections) == 2

    # First section
    assert sections[0].type == "hero"
    assert sections[0].data["id"] == "main-hero"
    assert sections[0].data["title"] == "Welcome"
    assert sections[0].data["description"] == "This is our website"

    # Second section
    assert sections[1].type == "features"
    assert sections[1].data["id"] == "our-features"


def test_section_includes_type_and_id(
    site_config_basic: SiteConfigModel,
    page_with_simple_sections: PageConfigFileStructure,
) -> None:
    """Test resolved sections include type and id."""
    engine = ResolutionEngine(site_config_basic, [page_with_simple_sections])
    sections = engine._resolve_sections(page_with_simple_sections)

    assert sections[0].type == "hero"
    assert sections[0].data["type"] == "hero"
    assert sections[0].data["id"] == "main-hero"


# =============================================================================
# TESTS: REFERENCE RESOLUTION IN SECTIONS
# =============================================================================


def test_reference_resolution_in_section(
    site_config_basic: SiteConfigModel,
    author_page: PageConfigFileStructure,
    page_with_section_references: PageConfigFileStructure,
) -> None:
    """Test references in sections are resolved."""
    engine = ResolutionEngine(site_config_basic, [author_page, page_with_section_references])
    sections = engine._resolve_sections(page_with_section_references)

    assert len(sections) == 1

    # Author reference should be resolved
    assert "author" in sections[0].data
    assert isinstance(sections[0].data["author"], dict)
    assert sections[0].data["author"]["page_id"] == "john_doe"
    assert sections[0].data["author"]["title"]["en"] == "John Doe"


def test_array_reference_resolution_in_section(
    site_config_basic: SiteConfigModel,
    author_page: PageConfigFileStructure,
    page_with_array_references: PageConfigFileStructure,
) -> None:
    """Test array references in sections are resolved."""
    engine = ResolutionEngine(site_config_basic, [author_page, page_with_array_references])
    sections = engine._resolve_sections(page_with_array_references)

    assert len(sections) == 1

    # Related array should be resolved
    assert "related" in sections[0].data
    assert isinstance(sections[0].data["related"], list)
    assert len(sections[0].data["related"]) == 1
    assert sections[0].data["related"][0]["page_id"] == "john_doe"


def test_nested_reference_resolution_in_section(
    site_config_basic: SiteConfigModel,
    author_page: PageConfigFileStructure,
    page_with_nested_references: PageConfigFileStructure,
) -> None:
    """Test nested references in sections are resolved."""
    engine = ResolutionEngine(site_config_basic, [author_page, page_with_nested_references])
    sections = engine._resolve_sections(page_with_nested_references)

    assert len(sections) == 1

    # Nested author reference should be resolved
    assert "metadata" in sections[0].data
    assert "author" in sections[0].data["metadata"]
    assert sections[0].data["metadata"]["author"]["page_id"] == "john_doe"


# =============================================================================
# TESTS: SECTION-SPECIFIC JSON-LD
# =============================================================================


def test_section_jsonld_generated(
    site_config_basic: SiteConfigModel,
    page_with_relevant_schemas: PageConfigFileStructure,
) -> None:
    """Test section-specific JSON-LD is generated."""
    engine = ResolutionEngine(site_config_basic, [page_with_relevant_schemas])
    sections = engine._resolve_sections(page_with_relevant_schemas)

    assert len(sections) == 1
    assert sections[0].schema_jsonld is not None
    assert sections[0].schema_jsonld["@type"] == "FAQPage"


def test_section_without_schemas_has_no_jsonld(
    site_config_basic: SiteConfigModel,
    page_with_simple_sections: PageConfigFileStructure,
) -> None:
    """Test sections without relevant_schemas have no JSON-LD."""
    engine = ResolutionEngine(site_config_basic, [page_with_simple_sections])
    sections = engine._resolve_sections(page_with_simple_sections)

    assert sections[0].schema_jsonld is None


# =============================================================================
# TESTS: EDGE CASES
# =============================================================================


def test_page_without_sections(
    site_config_basic: SiteConfigModel,
) -> None:
    """Test page without sections returns empty list."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list = Field(default_factory=list)

    page = PageConfigFileStructure(page_id="no_sections")
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="No Sections", meta_description="Empty"),
        slug="no-sections",
        sections=[],
    )

    engine = ResolutionEngine(site_config_basic, [page])
    sections = engine._resolve_sections(page)

    assert sections == []


def test_multiple_sections_all_resolved(
    site_config_basic: SiteConfigModel,
    author_page: PageConfigFileStructure,
) -> None:
    """Test multiple sections are all resolved correctly."""

    class MinimalSEO(BaseModel):
        title: str
        meta_description: str

    class SectionContentWithRef(BaseModel):
        title: str
        author: str

    class SectionWithRef(BaseModel):
        type: str
        id: str
        content: SectionContentWithRef

    class MinimalPageContent(BaseModel):
        seo: MinimalSEO
        slug: str | None = None
        sections: list[SectionWithRef]

    page = PageConfigFileStructure(page_id="multi_sections")
    page.en = MinimalPageContent(
        seo=MinimalSEO(title="Multi", meta_description="Multiple"),
        slug="multi",
        sections=[
            SectionWithRef(
                type="intro",
                id="intro",
                content=SectionContentWithRef(title="Intro", author="john_doe"),
            ),
            SectionWithRef(
                type="content",
                id="content",
                content=SectionContentWithRef(title="Content", author="john_doe"),
            ),
            SectionWithRef(
                type="outro",
                id="outro",
                content=SectionContentWithRef(title="Outro", author="john_doe"),
            ),
        ],
    )

    engine = ResolutionEngine(site_config_basic, [author_page, page])
    sections = engine._resolve_sections(page)

    assert len(sections) == 3
    # All should have resolved author
    for section in sections:
        assert section.data["author"]["page_id"] == "john_doe"
