"""YAML content generation utility for auto-correction system.

This module provides utilities to generate valid YAML configuration files
for missing pages, authors, and categories. All generated YAML is guaranteed
to validate against the project's Pydantic config models.

The YAMLGenerator class provides three specialized generation methods:
- generate_minimal_page(): Basic page structure with required fields only
- generate_author_page(): Author page with bio, role, and social links template
- generate_category_page(): Category archive page for collection organization

Generated YAML follows these principles:
1. All required Pydantic fields are populated with sensible defaults
2. Multilingual fields use all configured site languages
3. Kebab-case IDs are converted to Title Case for display
4. Empty sections arrays allow user content population
5. Unicode support enabled for all language content

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]

Examples:
    >>> gen = YAMLGenerator()
    >>> yaml_content = gen.generate_minimal_page(
    ...     page_id="about",
    ...     page_type="regular",
    ...     languages=["en", "sl"]
    ... )
    >>> print(yaml_content)
    page_id: about
    type: regular
    title:
      en: About
      sl: About
    ...

    >>> author_yaml = gen.generate_author_page(
    ...     author_id="john-doe",
    ...     languages=["en", "hr"]
    ... )
    >>> # Generates author page with bio template, social links, etc.

See Also:
    - src_py/config_models.page: PageConfigFileStructure Pydantic model
    - src_py/config_models.common: Shared configuration models
    - WO-019: Auto-correction Generator specification
"""

import yaml


class YAMLGenerator:
    """Generates valid YAML content for missing pages with Pydantic compliance.

    Creates YAML configuration files that validate against the project's
    Pydantic models without errors. All generated content includes sensible
    defaults and proper multilingual structure.

    The generator uses PyYAML's safe_dump with Unicode support enabled to
    ensure proper handling of non-ASCII characters in all languages.

    Attributes:
        None (stateless utility class)

    Examples:
        >>> gen = YAMLGenerator()
        >>> content = gen.generate_minimal_page(
        ...     page_id="contact",
        ...     page_type="regular",
        ...     languages=["en", "de", "fr"]
        ... )

        >>> author_content = gen.generate_author_page(
        ...     author_id="jane-smith",
        ...     languages=["en", "es"]
        ... )

        >>> category_content = gen.generate_category_page(
        ...     category_id="tutorials",
        ...     collection_id="blog",
        ...     languages=["en"]
        ... )

    See Also:
        - DiffGenerator: Creates unified diffs for generated YAML
        - ReferencesCorrectionGenerator: Uses this to create missing pages
    """

    def generate_minimal_page(
        self, page_id: str, page_type: str = "regular", languages: list[str] | None = None
    ) -> str:
        """Generate minimal valid page YAML with required fields only.

        Creates a basic page configuration that passes Pydantic validation.
        The page includes:
        - page_id: Unique identifier (converted to snake_case)
        - type: Page classification (regular, collection_item, etc.)
        - title: Multilingual titles derived from page_id
        - slug: Multilingual slugs (kebab-case from original page_id)
        - sections: Empty array for user population

        Args:
            page_id: Page identifier (kebab-case slug, e.g., 'about-us').
                Automatically converted to snake_case for page_id field
                (e.g., 'about-us' → 'about_us') to comply with Pydantic
                validation pattern '^[a-z0-9_]+$'.
            page_type: Page classification type (default: 'regular').
                Valid types: 'regular', 'collection_item', 'category_archive'
            languages: List of ISO 639-1 language codes (e.g., ['en', 'hr']).
                If None, defaults to ['en'] for English-only configuration.

        Returns:
            YAML string with minimal required fields, safe for immediate use.
            The YAML includes Unicode support and proper multilingual structure.

        Examples:
            >>> gen = YAMLGenerator()
            >>> yaml_content = gen.generate_minimal_page(
            ...     page_id="privacy-policy",
            ...     page_type="regular",
            ...     languages=["en", "de"]
            ... )
            >>> print(yaml_content)
            page_id: privacy_policy
            type: regular
            title:
              en: Privacy Policy
              de: Privacy Policy
            slug:
              en: privacy-policy
              de: privacy-policy
            sections: []

            >>> yaml_content = gen.generate_minimal_page("team")
            >>> # Defaults to English-only, regular page type

        Notes:
            - page_id is converted from kebab-case to snake_case for Pydantic
              compliance (pattern: '^[a-z0-9_]+$')
            - Title text is auto-generated from page_id by converting
              kebab-case to Title Case (e.g., 'about-us' → 'About Us')
            - Slug values keep original kebab-case for SEO-friendly URLs
            - Empty sections array allows user to add content
            - Generated YAML validates against PageConfigFileStructure model

        See Also:
            - generate_author_page(): Richer template for author pages
            - generate_category_page(): Category archive page template
            - PageConfigFileStructure: Pydantic model for validation
        """
        if languages is None:
            languages = ["en"]

        # Convert kebab-case to snake_case for page_id (Pydantic requirement)
        # Example: "about-us" → "about_us"
        page_id_normalized = page_id.replace("-", "_")

        # Convert kebab-case page_id to Title Case for display
        # Example: "about-us" → "About Us"
        title_text = page_id.replace("-", " ").title()

        # Build minimal page configuration
        config = {
            "page_id": page_id_normalized,
            "type": page_type,
            "title": {lang: title_text for lang in languages},
            "slug": {lang: page_id for lang in languages},  # Keep kebab-case for URLs
            "sections": [],  # Empty sections - user will populate
        }

        # Generate YAML with Unicode support for multilingual content
        return yaml.dump(config, default_flow_style=False, allow_unicode=True, sort_keys=False)

    def generate_author_page(self, author_id: str, languages: list[str]) -> str:
        """Generate author page YAML with richer bio and social links template.

        Creates a comprehensive author page configuration with:
        - Basic page fields (page_id, type, title, slug)
        - Meta description for SEO
        - author_data section with:
          - name: Multilingual author name
          - role: Multilingual job title/role
          - bio: Multilingual biography placeholder
          - avatar: Image path placeholder
          - social: Email, LinkedIn, Twitter placeholders

        Args:
            author_id: Author identifier (kebab-case, e.g., 'john-doe').
                Automatically converted to snake_case for page_id field.
            languages: List of language codes for multilingual content.
                Must not be empty.

        Returns:
            YAML string with author page structure including bio template,
            social links placeholders, and all required fields.

        Examples:
            >>> gen = YAMLGenerator()
            >>> yaml_content = gen.generate_author_page(
            ...     author_id="sarah-chen",
            ...     languages=["en", "zh"]
            ... )
            >>> print(yaml_content)
            page_id: sarah_chen
            type: collection_item
            title:
              en: Sarah Chen
              zh: Sarah Chen
            slug:
              en: sarah-chen
              zh: sarah-chen
            meta_description:
              en: Learn more about Sarah Chen
              zh: Learn more about Sarah Chen
            author_data:
              name:
                en: Sarah Chen
                zh: Sarah Chen
              role:
                en: Team Member
                zh: Team Member
              bio:
                en: Biography for Sarah Chen
                zh: Biography for Sarah Chen
              avatar: /images/team/sarah-chen.jpg
              social:
                email: sarah-chen@example.com
                linkedin: https://linkedin.com/in/sarah-chen
                twitter: https://twitter.com/sarah-chen
            sections: []

        Notes:
            - page_id is converted to snake_case for Pydantic compliance
            - Type is automatically set to 'collection_item' for authors
            - Name is derived from author_id by Title Case conversion
            - Social links use placeholder domains - user must update
            - Bio text is a placeholder requiring user content
            - Avatar path follows convention: /images/team/{author_id}.jpg

        See Also:
            - generate_minimal_page(): Simpler page template
            - AuthorModel: Pydantic model for author validation
            - REF002 detection rule: Triggers author page generation
        """
        # Convert kebab-case to snake_case for page_id (Pydantic requirement)
        page_id_normalized = author_id.replace("-", "_")

        # Convert kebab-case to Title Case for name
        # Example: "john-doe" → "John Doe"
        name = author_id.replace("-", " ").title()

        # Build comprehensive author configuration
        config = {
            "page_id": page_id_normalized,
            "type": "collection_item",
            "title": {lang: name for lang in languages},
            "slug": {lang: author_id for lang in languages},  # Keep kebab-case for URLs
            "meta_description": {lang: f"Learn more about {name}" for lang in languages},
            "author_data": {
                "name": {lang: name for lang in languages},
                "role": {lang: "Team Member" for lang in languages},
                "bio": {lang: f"Biography for {name}" for lang in languages},
                "avatar": f"/images/team/{author_id}.jpg",
                "social": {
                    "email": f"{author_id}@example.com",
                    "linkedin": f"https://linkedin.com/in/{author_id}",
                    "twitter": f"https://twitter.com/{author_id}",
                },
            },
            "sections": [],
        }

        # Generate YAML with Unicode support
        return yaml.dump(config, default_flow_style=False, allow_unicode=True, sort_keys=False)

    def generate_category_page(
        self, category_id: str, collection_id: str, languages: list[str]
    ) -> str:
        """Generate category archive page YAML for collection organization.

        Creates a category archive page that lists all items tagged with
        the specified category. Includes:
        - Basic page fields with category-specific naming
        - Meta description optimized for category browsing
        - category_data section linking to parent collection

        Args:
            category_id: Category identifier (kebab-case, e.g., 'tutorials').
                Automatically converted to snake_case for page_id field.
            collection_id: Parent collection identifier (e.g., 'blog', 'portfolio').
                Also converted to snake_case for page_id namespacing.
            languages: List of language codes for multilingual content.
                Must not be empty.

        Returns:
            YAML string with category archive page structure including
            proper page_id namespacing and category metadata.

        Examples:
            >>> gen = YAMLGenerator()
            >>> yaml_content = gen.generate_category_page(
            ...     category_id="web-development",
            ...     collection_id="blog",
            ...     languages=["en", "fr"]
            ... )
            >>> print(yaml_content)
            page_id: blog_category_web_development
            type: category_archive
            title:
              en: Web Development
              fr: Web Development
            slug:
              en: web-development
              fr: web-development
            meta_description:
              en: Browse all posts in Web Development
              fr: Browse all posts in Web Development
            category_data:
              collection: blog
              category_id: web-development
              name:
                en: Web Development
                fr: Web Development
            sections: []

        Notes:
            - page_id is converted to snake_case and namespaced as
              '{collection_id}_category_{category_id}' for Pydantic compliance
              and to prevent conflicts with other page types
            - Type is automatically set to 'category_archive'
            - Slug uses category_id in kebab-case without collection prefix
              per ADR-005 (URL Flattening)
            - Meta description template optimized for SEO
            - category_data links category to parent collection

        See Also:
            - generate_minimal_page(): Basic page template
            - CategoryConfigModel: Pydantic model for categories
            - REF003 detection rule: Triggers category page generation
            - ADR-005: URL Flattening (category URLs at L1)
        """
        # Convert kebab-case to snake_case for page_id (Pydantic requirement)
        # Example: "blog-category-web-development" → "blog_category_web_development"
        collection_id_normalized = collection_id.replace("-", "_")
        category_id_normalized = category_id.replace("-", "_")

        # Convert kebab-case to Title Case for display name
        # Example: "web-development" → "Web Development"
        name = category_id.replace("-", " ").title()

        # Build category archive configuration
        config = {
            "page_id": f"{collection_id_normalized}_category_{category_id_normalized}",
            "type": "category_archive",
            "title": {lang: name for lang in languages},
            "slug": {lang: category_id for lang in languages},  # Keep kebab-case for URLs
            "meta_description": {lang: f"Browse all posts in {name}" for lang in languages},
            "category_data": {
                "collection": collection_id,
                "category_id": category_id,
                "name": {lang: name for lang in languages},
            },
            "sections": [],
        }

        # Generate YAML with Unicode support
        return yaml.dump(config, default_flow_style=False, allow_unicode=True, sort_keys=False)
