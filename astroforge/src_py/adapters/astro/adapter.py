"""Astro framework adapter — generates a complete Astro project from WebsiteModel.

This module implements ``AstroAdapter``, the primary entry point for Phase D.4.4.
It consumes a compiled ``WebsiteModel`` and produces a ready-to-run Astro project
by rendering Jinja2 templates from the ``templates_astro/`` directory.

Generation pipeline:
    1. Discover all ``.j2`` templates in ``templates_astro/``.
    2. Render **config** templates (``astro.config.mjs``, ``package.json``, …)
       with the site-level context.
    3. Render **layout/component/style** templates (mirror path, strip ``.j2``)
       with the site-level context.
    4. Render **utility** templates (``src/utils/``) with no variables.
    5. Render the **generic page** template once per page × language.
    6. Copy ``public/`` static assets verbatim.
    7. Return an ``AdapterResult`` dataclass summarising the outcome.

Output layout (default language = ``en``, additional language = ``sl``):
    output_dir/
        astro.config.mjs
        package.json
        tsconfig.json
        env.d.ts
        src/
            layouts/   ← component/layout templates rendered
            components/
            utils/
            pages/
                index.astro        ← default-lang home page
                about.astro        ← default-lang page
                sl/
                    index.astro    ← non-default-lang home page
                    o-nas.astro    ← non-default-lang page
        public/
            favicon.svg
            placeholder/
"""

from __future__ import annotations

import json
import logging
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, TemplateNotFound

from src_py.adapters.astro.context_builder import build_page_context, build_site_context
from src_py.model_builder.model_schema import WebsiteModel

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Template categories
# ---------------------------------------------------------------------------

# Names of config-file templates that live at the root of templates_astro/
_CONFIG_TEMPLATE_NAMES: frozenset[str] = frozenset(
    {
        "astro.config.mjs.j2",
        "package.json.j2",
        "tsconfig.json.j2",
        "env.d.ts.j2",
        "eslint.config.js.j2",
        ".prettierrc.j2",
        ".prettierrc.cjs.j2",
        ".prettierignore.j2",
        ".gitignore.j2",
    }
)

# Sub-paths (relative to templates_astro/) that hold component/layout templates
_COMPONENT_PREFIXES: tuple[str, ...] = (
    "src/layouts/",
    "src/components/",
    "src/styles/",
)

# The single generic page template (relative to templates_astro/)
_PAGE_TEMPLATE: str = "src/pages/generic-page.astro.j2"

# Prefix for utility templates
_UTIL_PREFIX: str = "src/utils/"

# Prefix for specialty page templates (author-page, blog-post, etc.)
# These are copied verbatim — they contain page-specific Jinja2 vars not available
# at site-context time.  Only generic-page.astro.j2 is rendered by the adapter.
_PAGES_PREFIX: str = "src/pages/"


# =============================================================================
# RESULT DATACLASS
# =============================================================================


@dataclass
class AdapterResult:
    """Result returned by ``AstroAdapter.generate()``.

    Attributes:
        output_dir: The directory where the Astro project was written.
        pages_written: Number of page ``.astro`` files written.
        files_written: Total number of files written (pages + config + components).
        errors: List of error messages encountered during generation.
            Non-fatal errors are collected here rather than raising.
    """

    output_dir: Path
    pages_written: int
    files_written: int
    errors: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        """``True`` if generation completed with no errors."""
        return len(self.errors) == 0


# =============================================================================
# ADAPTER
# =============================================================================


class AstroAdapter:
    """Generates a complete Astro project from a compiled ``WebsiteModel``.

    This adapter reads Jinja2 templates from ``templates_astro/`` (at the
    project root) and renders them into a fully structured Astro project
    inside ``output_dir``.

    Each template type is rendered with an appropriate context:

    - **Config templates** (top-level ``.j2`` files): site-level context.
    - **Component/layout/style templates** (``src/layouts/``, ``src/components/``,
      ``src/styles/``): site-level context, mirrored output path.
    - **Utility templates** (``src/utils/``): empty context (no variables).
    - **Page template** (``src/pages/generic-page.astro.j2``): per-page,
      per-language context; written to ``src/pages/{slug}.astro`` (default lang)
      or ``src/pages/{lang}/{slug}.astro`` (non-default langs).

    Attributes:
        output_dir: Target directory for generated Astro project.

    Example:
        >>> result = AstroAdapter(model, Path("output/my-site")).generate()
        >>> print(f"Done: {result.pages_written} pages, {result.files_written} files")
    """

    def __init__(
        self,
        model: WebsiteModel,
        output_dir: Path,
        templates_dir: Path | None = None,
        css_path: Path | None = None,
    ) -> None:
        """Initialise the Astro adapter.

        Args:
            model: The compiled ``WebsiteModel`` to generate the project from.
            output_dir: Directory where the Astro project will be written.
                Created automatically (with parents) if it does not exist.
            templates_dir: Path to the Jinja2 template tree.  Defaults to
                ``<project_root>/templates_astro/`` (resolved relative to this
                source file at ``src_py/adapters/astro/adapter.py``).
            css_path: Optional path to a CSS file that will overwrite
                ``src/styles/global.css`` in the output after template rendering.
                Use this to inject the project's master CSS (e.g.
                ``config/master.css``) instead of the placeholder in the
                template tree.
        """
        self._model = model
        self.output_dir = output_dir
        self._css_path = css_path

        if templates_dir is not None:
            self._templates_dir = templates_dir
        else:
            # Resolve: src_py/adapters/astro/adapter.py → go up 4 levels to project root
            self._templates_dir = Path(__file__).parent.parent.parent.parent / "templates_astro"

        self._env = self._create_jinja_env()

    # -----------------------------------------------------------------------
    # Internal helpers
    # -----------------------------------------------------------------------

    def _create_jinja_env(self) -> Environment:
        """Create and configure the Jinja2 rendering environment.

        Returns:
            A ``jinja2.Environment`` with ``FileSystemLoader`` pointing at
            ``templates_astro/``, auto-escaping disabled, block trimming
            enabled, and a ``tojson`` filter registered.
        """
        env = Environment(  # nosec B701 — generating source code files, not HTML served to users
            loader=FileSystemLoader(str(self._templates_dir)),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        # Register tojson filter for templates that need to embed dicts/lists.
        env.filters["tojson"] = json.dumps
        return env

    def _render(self, template_name: str, context: dict[str, Any]) -> str:
        """Render a single Jinja2 template.

        Args:
            template_name: Path to the template relative to ``templates_astro/``.
            context: Variables to expose in the template.

        Returns:
            Rendered template string.

        Raises:
            jinja2.TemplateNotFound: If the template does not exist.
            jinja2.TemplateError: If rendering fails.
        """
        template = self._env.get_template(template_name)
        return template.render(**context)

    # -----------------------------------------------------------------------
    # Template discovery & categorisation
    # -----------------------------------------------------------------------

    def _discover_templates(
        self,
    ) -> tuple[list[str], list[str], str | None, list[str], list[str]]:
        """Walk ``templates_astro/`` and categorise all ``.j2`` files.

        Categories:
            - **config**: Top-level files matching ``_CONFIG_TEMPLATE_NAMES``.
            - **component**: Files under ``src/layouts/``, ``src/components/``,
              or ``src/styles/``.
            - **page**: The single ``src/pages/generic-page.astro.j2`` template.
            - **utility**: Files under ``src/utils/``.
            - **passthrough**: Other files under ``src/pages/`` (specialty page
              templates such as ``blog-post.astro.j2``, ``author-page.astro.j2``,
              etc.).  These contain page-type-specific Jinja2 variables that are
              not available at site-context time; they are copied verbatim to
              the output rather than rendered.

        Any ``.j2`` file that does not match any category is treated as a
        component template and a warning is logged.

        Returns:
            Tuple of ``(config_templates, component_templates,
            page_template, utility_templates, passthrough_templates)`` where
            each list contains paths relative to ``templates_astro/`` and
            ``page_template`` is ``None`` if the file is absent.
        """
        config_templates: list[str] = []
        component_templates: list[str] = []
        page_template: str | None = None
        utility_templates: list[str] = []
        passthrough_templates: list[str] = []

        for abs_path in sorted(self._templates_dir.rglob("*.j2")):
            rel_path = abs_path.relative_to(self._templates_dir)
            rel_str = str(rel_path)

            # Config templates live at the root level (no subdirectory)
            if rel_path.parent == Path(".") and rel_path.name in _CONFIG_TEMPLATE_NAMES:
                config_templates.append(rel_str)

            # The generic page template (used for all page renderings)
            elif rel_str == _PAGE_TEMPLATE:
                page_template = rel_str

            # Utility templates (rendered with no context)
            elif rel_str.startswith(_UTIL_PREFIX):
                utility_templates.append(rel_str)

            # Component / layout / style templates
            elif any(rel_str.startswith(prefix) for prefix in _COMPONENT_PREFIXES):
                component_templates.append(rel_str)

            # Specialty page templates — copy verbatim, do not render
            elif rel_str.startswith(_PAGES_PREFIX):
                passthrough_templates.append(rel_str)

            else:
                # Unknown category — treat as component but warn
                logger.warning(
                    "Unrecognised template category for '%s'; treating as component.",
                    rel_str,
                )
                component_templates.append(rel_str)

        logger.debug(
            "Template discovery: %d config, %d component, page=%s, " "%d utility, %d passthrough",
            len(config_templates),
            len(component_templates),
            page_template,
            len(utility_templates),
            len(passthrough_templates),
        )
        return (
            config_templates,
            component_templates,
            page_template,
            utility_templates,
            passthrough_templates,
        )

    # -----------------------------------------------------------------------
    # Rendering helpers
    # -----------------------------------------------------------------------

    def _render_config_templates(
        self,
        templates: list[str],
        site_ctx: dict[str, Any],
    ) -> tuple[int, list[str]]:
        """Render top-level config file templates.

        Config templates (e.g. ``astro.config.mjs.j2``) are rendered with the
        site context and written to the root of ``output_dir`` with the
        ``.j2`` suffix removed.

        Args:
            templates: List of template paths relative to ``templates_astro/``.
            site_ctx: Site-level Jinja2 context.

        Returns:
            Tuple of ``(files_written, errors)``.
        """
        files_written = 0
        errors: list[str] = []

        for tmpl_rel in templates:
            try:
                rendered = self._render(tmpl_rel, site_ctx)
                # Strip .j2 → output at root of output_dir
                output_name = Path(tmpl_rel).name.removesuffix(".j2")
                output_path = self.output_dir / output_name
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(rendered, encoding="utf-8")
                files_written += 1
                logger.debug("Config: %s → %s", tmpl_rel, output_path.name)
            except TemplateNotFound as exc:
                errors.append(f"Config template not found: {exc}")
                logger.error("Config template not found: %s", exc)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Config template '{tmpl_rel}': {exc}")
                logger.error("Failed to render config template '%s': %s", tmpl_rel, exc)

        return files_written, errors

    def _render_component_templates(
        self,
        templates: list[str],
        site_ctx: dict[str, Any],
    ) -> tuple[int, list[str]]:
        """Render layout, component, and style templates.

        The output path mirrors the template path relative to ``templates_astro/``
        under ``output_dir``, with the ``.j2`` suffix removed.

        Args:
            templates: List of template paths relative to ``templates_astro/``.
            site_ctx: Site-level Jinja2 context.

        Returns:
            Tuple of ``(files_written, errors)``.
        """
        files_written = 0
        errors: list[str] = []

        for tmpl_rel in templates:
            try:
                rendered = self._render(tmpl_rel, site_ctx)
                # Mirror path, strip .j2
                output_rel = tmpl_rel.removesuffix(".j2")
                output_path = self.output_dir / output_rel
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(rendered, encoding="utf-8")
                files_written += 1
                logger.debug("Component: %s → %s", tmpl_rel, output_rel)
            except TemplateNotFound as exc:
                errors.append(f"Component template not found: {exc}")
                logger.error("Component template not found: %s", exc)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Component template '{tmpl_rel}': {exc}")
                logger.error("Failed to render component template '%s': %s", tmpl_rel, exc)

        return files_written, errors

    def _render_utility_templates(
        self,
        templates: list[str],
    ) -> tuple[int, list[str]]:
        """Render utility templates with an empty context.

        Utility files (e.g. TypeScript helpers in ``src/utils/``) typically
        contain no Jinja2 variables; they are rendered with an empty context
        so the template engine strips block markers while leaving content intact.

        Args:
            templates: List of template paths relative to ``templates_astro/``.

        Returns:
            Tuple of ``(files_written, errors)``.
        """
        files_written = 0
        errors: list[str] = []

        for tmpl_rel in templates:
            try:
                rendered = self._render(tmpl_rel, {})
                output_rel = tmpl_rel.removesuffix(".j2")
                output_path = self.output_dir / output_rel
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(rendered, encoding="utf-8")
                files_written += 1
                logger.debug("Utility: %s → %s", tmpl_rel, output_rel)
            except TemplateNotFound as exc:
                errors.append(f"Utility template not found: {exc}")
                logger.error("Utility template not found: %s", exc)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Utility template '{tmpl_rel}': {exc}")
                logger.error("Failed to render utility template '%s': %s", tmpl_rel, exc)

        return files_written, errors

    def _copy_passthrough_templates(
        self,
        templates: list[str],
    ) -> tuple[int, list[str]]:
        """Copy specialty page templates verbatim to the output directory.

        Specialty page templates (e.g. ``blog-post.astro.j2``,
        ``author-page.astro.j2``) contain page-type-specific Jinja2 variables
        (``posts``, ``author``, ``tag``, etc.) that are injected by the
        ASTROFORGE generator's data layer, not the adapter's site context.
        Rather than attempting to render them (which would fail with
        ``Undefined`` serialisation errors), we copy them with the ``.j2``
        suffix removed so they are available in the output tree for any
        downstream tooling that may need them.

        Args:
            templates: List of template paths relative to ``templates_astro/``.

        Returns:
            Tuple of ``(files_copied, errors)``.
        """
        files_copied = 0
        errors: list[str] = []

        for tmpl_rel in templates:
            src_path = self._templates_dir / tmpl_rel
            # Strip .j2 suffix — output mirrors the template tree
            output_rel = tmpl_rel.removesuffix(".j2")
            output_path = self.output_dir / output_rel
            output_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(src_path, output_path)
                files_copied += 1
                logger.debug("Passthrough: %s → %s", tmpl_rel, output_rel)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Passthrough copy '{tmpl_rel}': {exc}")
                logger.error("Failed to copy passthrough template '%s': %s", tmpl_rel, exc)

        return files_copied, errors

    def _render_page_templates(
        self,
        page_template: str,
    ) -> tuple[int, int, list[str]]:
        """Render one ``.astro`` page file per page × language.

        Uses the slug extracted from ``page.url.path[lang_code]`` to determine
        the output filename:

        - Default language: ``output_dir/src/pages/{slug}.astro``
        - Non-default language: ``output_dir/src/pages/{lang}/{slug}.astro``

        The home page (slug ``""``) maps to ``index.astro``.

        Collection pages are rendered at the collection URL; their
        ``collection_items`` are available in the template context.

        Args:
            page_template: Relative path to the generic page template.

        Returns:
            Tuple of ``(pages_written, files_written, errors)``.
        """
        pages_written = 0
        files_written = 0
        errors: list[str] = []

        default_lang = self._model.meta.default_language

        for page in self._model.pages:
            for lang_code in self._model.meta.languages:
                # Skip languages for which this page has no URL path
                if lang_code not in page.url.path:
                    logger.debug(
                        "Page '%s' has no path for language '%s', skipping.",
                        page.id,
                        lang_code,
                    )
                    continue

                try:
                    page_ctx = build_page_context(self._model, page, lang_code)
                    rendered = self._render(page_template, page_ctx)

                    # Determine slug from the language-specific URL path.
                    # Non-default language URLs already carry the lang prefix
                    # (e.g. "/en/about/") so we strip it before using it as
                    # a filename inside src/pages/{lang}/ to avoid doubling.
                    raw_path = page.url.path[lang_code]
                    slug = raw_path.strip("/") or "index"

                    if lang_code != default_lang:
                        lang_prefix = f"{lang_code}/"
                        if slug.startswith(lang_prefix):
                            slug = slug[len(lang_prefix) :] or "index"
                        elif slug == lang_code:
                            slug = "index"

                    # Determine output path (no lang prefix for default language)
                    if lang_code == default_lang:
                        output_path = self.output_dir / "src" / "pages" / f"{slug}.astro"
                    else:
                        output_path = (
                            self.output_dir / "src" / "pages" / lang_code / f"{slug}.astro"
                        )

                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    output_path.write_text(rendered, encoding="utf-8")
                    pages_written += 1
                    files_written += 1
                    logger.debug(
                        "Page '%s' [%s] → %s",
                        page.id,
                        lang_code,
                        output_path.relative_to(self.output_dir),
                    )

                except TemplateNotFound as exc:
                    msg = f"Page template not found for page '{page.id}' " f"[{lang_code}]: {exc}"
                    errors.append(msg)
                    logger.error(msg)
                except Exception as exc:  # noqa: BLE001
                    msg = f"Failed to render page '{page.id}' [{lang_code}]: {exc}"
                    errors.append(msg)
                    logger.error(msg)

        return pages_written, files_written, errors

    def _copy_public_assets(self) -> tuple[int, list[str]]:
        """Copy ``public/`` static assets verbatim to ``output_dir/public/``.

        Files are copied with ``shutil.copy2`` (preserving metadata).
        Binary files (images, icons) are copied as-is.

        Returns:
            Tuple of ``(files_copied, errors)``.
        """
        public_src = self._templates_dir / "public"
        public_dst = self.output_dir / "public"

        if not public_src.exists():
            logger.debug("No public/ directory found in templates; skipping asset copy.")
            return 0, []

        files_copied = 0
        errors: list[str] = []

        for src_file in sorted(public_src.rglob("*")):
            if not src_file.is_file():
                continue
            rel = src_file.relative_to(public_src)
            dst_file = public_dst / rel
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(src_file, dst_file)
                files_copied += 1
                logger.debug("Asset: public/%s", rel)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Failed to copy asset '{rel}': {exc}")
                logger.error("Failed to copy asset '%s': %s", rel, exc)

        return files_copied, errors

    def _copy_static_src_files(self) -> tuple[int, list[str]]:
        """Copy non-``.j2`` static files from ``src/`` verbatim to output.

        Some files in the template tree (e.g. ``src/styles/global.css``,
        ``src/utils/markdown.ts``) are plain static files, not Jinja2
        templates.  They must be copied as-is to the output directory.

        Returns:
            Tuple of ``(files_copied, errors)``.
        """
        src_root = self._templates_dir / "src"
        if not src_root.exists():
            return 0, []

        files_copied = 0
        errors: list[str] = []

        for src_file in sorted(src_root.rglob("*")):
            if not src_file.is_file():
                continue
            if src_file.suffix == ".j2":
                continue  # handled by template rendering pipeline
            rel = src_file.relative_to(self._templates_dir)
            dst_file = self.output_dir / rel
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            try:
                shutil.copy2(src_file, dst_file)
                files_copied += 1
                logger.debug("Static src file: %s", rel)
            except Exception as exc:  # noqa: BLE001
                errors.append(f"Failed to copy static src file '{rel}': {exc}")
                logger.error("Failed to copy static src file '%s': %s", rel, exc)

        return files_copied, errors

    # -----------------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------------

    def generate(self) -> AdapterResult:
        """Generate the complete Astro project from the ``WebsiteModel``.

        Orchestrates all rendering steps:

        1. Validate that the template directory exists.
        2. Create the output directory.
        3. Discover and categorise all ``.j2`` templates.
        4. Build shared site context.
        5. Render config templates.
        6. Render component/layout/style templates.
        7. Render utility templates.
        8. Copy specialty page templates verbatim (no rendering).
        9. Render page templates (one per page × language).
        10. Copy ``public/`` static assets.

        All errors are collected into ``AdapterResult.errors`` without raising,
        so the caller can inspect partial results.

        Returns:
            ``AdapterResult`` with the output directory, file/page counts,
            and any errors that occurred.

        Example:
            >>> result = AstroAdapter(model, Path("output/site")).generate()
            >>> if result.success:
            ...     print(f"Generated {result.pages_written} pages")
            ... else:
            ...     for e in result.errors:
            ...         print(f"Error: {e}")
        """
        all_errors: list[str] = []
        total_files = 0
        total_pages = 0

        # 1. Validate template directory
        if not self._templates_dir.exists():
            msg = f"Templates directory not found: {self._templates_dir}"
            logger.error(msg)
            return AdapterResult(
                output_dir=self.output_dir,
                pages_written=0,
                files_written=0,
                errors=[msg],
            )

        logger.info(
            "Starting Astro generation: templates=%s, output=%s",
            self._templates_dir,
            self.output_dir,
        )

        # 2. Ensure output directory exists
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 3. Discover templates
        (
            config_tmpls,
            component_tmpls,
            page_tmpl,
            utility_tmpls,
            passthrough_tmpls,
        ) = self._discover_templates()

        # 4. Build shared site context (reused across config/component/utility renders)
        site_ctx = build_site_context(self._model)

        # 5. Render config templates
        n, errs = self._render_config_templates(config_tmpls, site_ctx)
        total_files += n
        all_errors.extend(errs)

        # 6. Render component/layout/style templates
        n, errs = self._render_component_templates(component_tmpls, site_ctx)
        total_files += n
        all_errors.extend(errs)

        # 7. Render utility templates
        n, errs = self._render_utility_templates(utility_tmpls)
        total_files += n
        all_errors.extend(errs)

        # 8. Copy specialty page templates verbatim (no rendering)
        n, errs = self._copy_passthrough_templates(passthrough_tmpls)
        total_files += n
        all_errors.extend(errs)

        # 9. Render page templates
        if page_tmpl is not None:
            pages, n, errs = self._render_page_templates(page_tmpl)
            total_pages += pages
            total_files += n
            all_errors.extend(errs)
        else:
            logger.warning(
                "No page template found at '%s'; no pages will be rendered.",
                _PAGE_TEMPLATE,
            )
            all_errors.append(
                f"Page template not found: {_PAGE_TEMPLATE}. "
                "No pages were rendered. Ensure templates_astro/ is fully populated."
            )

        # 10. Copy non-.j2 static files from src/ (global.css, markdown.ts, etc.)
        n, errs = self._copy_static_src_files()
        total_files += n
        all_errors.extend(errs)

        # 11. Copy public/ assets
        n, errs = self._copy_public_assets()
        total_files += n
        all_errors.extend(errs)

        # 12. Overwrite src/styles/global.css with project master CSS if provided
        if self._css_path is not None:
            css_dest = self.output_dir / "src" / "styles" / "global.css"
            try:
                css_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(self._css_path, css_dest)
                logger.info("Copied master CSS: %s → %s", self._css_path, css_dest)
                total_files += 1
            except Exception as exc:
                err = f"Failed to copy master CSS '{self._css_path}': {exc}"
                logger.error(err)
                all_errors.append(err)

        logger.info(
            "Astro generation complete: %d pages, %d files total, %d error(s)",
            total_pages,
            total_files,
            len(all_errors),
        )

        return AdapterResult(
            output_dir=self.output_dir,
            pages_written=total_pages,
            files_written=total_files,
            errors=all_errors,
        )
