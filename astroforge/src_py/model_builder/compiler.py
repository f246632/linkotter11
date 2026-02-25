"""Model compilation pipeline for ASTROFORGE.

This module provides the ModelCompiler class that orchestrates the complete
compilation process from YAML configs to framework-agnostic MODEL files.

Compilation Pipeline:
    1. Load and validate configs from directory
    2. Initialize ResolutionEngine
    3. Resolve all pages (URL, Head, Sections, Breadcrumbs)
    4. Build asset manifest
    5. Generate sitemaps per language
    6. Create WebsiteModel
    7. Write to JSON or MessagePack format

Python 3.14.2 Features Used:
- Type annotations without string quotes (PEP 649)
- Modern type hints with | operator instead of Optional/Union
- list[T] and dict[K,V] instead of List[T] and Dict[K,V]
- Path operations with pathlib
"""

import logging
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import msgpack
from pydantic import BaseModel, Field, ValidationError

from src_py.config_models.page import PageConfigFileStructure
from src_py.config_models.site import SiteConfigModel
from src_py.model_builder.model_schema import (
    AssetManifest,
    ModelMeta,
    ResolvedPage,
    WebsiteModel,
)
from src_py.model_builder.resolver import ResolutionEngine

logger = logging.getLogger(__name__)

# =============================================================================
# COMPILATION RESULT MODEL
# =============================================================================


class CompilationResult(BaseModel):
    """Result of compilation process with statistics and timing.

    Contains metadata about the compilation, including success status,
    output location, and detailed statistics about the compiled MODEL.

    Attributes:
        success: Whether compilation completed successfully
        output_path: Path where MODEL was written
        format: Output format used (json or msgpack)
        stats: Compilation statistics (page count, timing, etc.)
        errors: List of error messages if compilation failed

    Examples:
        >>> result = CompilationResult(
        ...     success=True,
        ...     output_path=Path("output/site.model.msgpack"),
        ...     format="msgpack",
        ...     stats={
        ...         "pages": 50,
        ...         "sections": 125,
        ...         "assets": 200,
        ...         "load_time": 0.5,
        ...         "resolve_time": 2.3,
        ...         "total_time": 3.1
        ...     }
        ... )
        >>> result.success
        True
    """

    success: bool = Field(..., description="Whether compilation completed successfully")
    output_path: Path = Field(..., description="Path where MODEL was written")
    format: Literal["json", "msgpack"] = Field(..., description="Output format used")
    stats: dict[str, Any] = Field(default_factory=dict, description="Compilation statistics")
    errors: list[str] = Field(default_factory=list, description="Error messages if failed")


# =============================================================================
# CACHE MODELS
# =============================================================================


class CacheEntry(BaseModel):
    """Cache entry for a single page.

    Tracks the source file path and modification time for cache invalidation.

    Attributes:
        page_id: Unique identifier for the page
        source_file: Path to the source YAML file (relative to config_dir)
        mtime: Modification time of source file (Unix timestamp)
        dependencies: List of files this page depends on (e.g., site_config.yaml)

    Examples:
        >>> entry = CacheEntry(
        ...     page_id="blog/post-1",
        ...     source_file="pages/blog-colllection/post-1.yaml",
        ...     mtime=1707664800.0,
        ...     dependencies=["site_config.yaml"]
        ... )
    """

    page_id: str = Field(..., description="Unique page identifier")
    source_file: str = Field(..., description="Relative path to source YAML")
    mtime: float = Field(..., description="Source file modification time (Unix timestamp)")
    dependencies: list[str] = Field(default_factory=list, description="Files this page depends on")


class CacheIndex(BaseModel):
    """Index of all cached pages for incremental compilation.

    Tracks modification times of all source files to determine which pages
    need recompilation.

    Attributes:
        version: Cache format version (for compatibility)
        created_at: When cache was created
        last_updated: When cache was last updated
        site_config_mtime: Modification time of site_config.yaml
        entries: Map of page_id → CacheEntry

    Examples:
        >>> index = CacheIndex(
        ...     version="1.0",
        ...     site_config_mtime=1707664800.0,
        ...     entries={"home": CacheEntry(...)}
        ... )
    """

    version: str = Field(default="1.0", description="Cache format version")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC), description="Cache creation time"
    )
    last_updated: datetime = Field(
        default_factory=lambda: datetime.now(UTC), description="Last update time"
    )
    site_config_mtime: float = Field(..., description="site_config.yaml modification time")
    entries: dict[str, CacheEntry] = Field(
        default_factory=dict, description="page_id → CacheEntry mapping"
    )


# =============================================================================
# MODEL COMPILER
# =============================================================================


class ModelCompiler:
    """Compiles YAML configs into complete framework-agnostic MODEL.

    The ModelCompiler orchestrates the full compilation pipeline from config
    files to compiled MODEL. It integrates the ResolutionEngine (D.3.2) with
    asset scanning, sitemap generation, and output writing.

    Architecture:
        CONFIG (YAML) → ModelCompiler → MODEL (MessagePack/JSON) → ADAPTER

    Compilation Process:
        1. Load site_config.yaml and all pages from pages/
        2. Validate all configs using Pydantic models
        3. Initialize ResolutionEngine with loaded configs
        4. Resolve all pages (URLs, references, head tags, sections)
        5. Build asset manifest (images, fonts)
        6. Generate sitemaps per language
        7. Create complete WebsiteModel
        8. Write to JSON or MessagePack format

    Attributes:
        config_dir: Root directory containing config/ folder
        cache_dir: Directory for compilation cache (.astroforge/model-cache/)

    Examples:
        >>> compiler = ModelCompiler(Path("config/myproject"))
        >>> result = compiler.compile(
        ...     output_path=Path("output/myproject.model.msgpack"),
        ...     format="msgpack"
        ... )
        >>> result.success
        True
        >>> result.stats["pages"]
        50
    """

    def __init__(self, config_dir: Path):
        """Initialize ModelCompiler for a config directory.

        Args:
            config_dir: Path to config directory (e.g., config/myproject/)

        Raises:
            ValueError: If config_dir doesn't exist or isn't a directory
        """
        if not config_dir.exists():
            raise ValueError(f"Config directory does not exist: {config_dir}")

        if not config_dir.is_dir():
            raise ValueError(f"Config path is not a directory: {config_dir}")

        self.config_dir = config_dir
        self.cache_dir = config_dir / ".astroforge" / "model-cache"

        # Create cache directory if it doesn't exist
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        logger.info("Initialized ModelCompiler for: %s", config_dir)

    def compile(
        self,
        output_path: Path,
        format: Literal["json", "msgpack"] = "msgpack",
    ) -> CompilationResult:
        """Compile configs into complete MODEL.

        Performs full compilation of all configs in the config directory,
        producing a complete, framework-agnostic website MODEL.

        Args:
            output_path: Where to write the MODEL file
            format: Output format - 'msgpack' (production) or 'json' (debugging)

        Returns:
            CompilationResult with success status, statistics, and timing

        Raises:
            ValueError: If configs are invalid
            IOError: If unable to write output file

        Examples:
            >>> compiler = ModelCompiler(Path("config/myproject"))
            >>> result = compiler.compile(
            ...     output_path=Path("output/myproject.model.msgpack")
            ... )
            >>> print(f"Compiled {result.stats['pages']} pages in {result.stats['total_time']:.2f}s")
            Compiled 50 pages in 3.14s
        """
        logger.info("=" * 80)
        logger.info("Starting MODEL compilation")
        logger.info("Config directory: %s", self.config_dir)
        logger.info("Output path: %s", output_path)
        logger.info("Output format: %s", format)
        logger.info("=" * 80)

        start_time = time.time()
        errors: list[str] = []

        try:
            # Step 1: Load and validate configs
            logger.info("Step 1: Loading configs...")
            load_start = time.time()
            site_config, pages = self._load_configs()
            load_time = time.time() - load_start
            logger.info("Loaded site config and %d pages in %.3fs", len(pages), load_time)

            # Step 2: Initialize resolution engine
            logger.info("Step 2: Initializing resolution engine...")
            resolver = ResolutionEngine(site_config, pages)
            logger.info("Resolution engine initialized")

            # Step 3: Resolve all pages
            logger.info("Step 3: Resolving %d pages...", len(pages))
            resolve_start = time.time()
            resolved_pages = self._resolve_all_pages(resolver, pages)
            resolve_time = time.time() - resolve_start
            logger.info("Resolved %d pages in %.3fs", len(resolved_pages), resolve_time)

            # Step 4: Build asset manifest
            logger.info("Step 4: Building asset manifest...")
            asset_start = time.time()
            assets = self._build_asset_manifest()
            asset_time = time.time() - asset_start
            logger.info(
                "Built asset manifest (%d images, %d fonts) in %.3fs",
                len(assets.images),
                len(assets.fonts),
                asset_time,
            )

            # Step 5: Generate sitemaps
            logger.info("Step 5: Generating sitemaps...")
            sitemap_start = time.time()
            sitemaps = self._generate_sitemaps(resolved_pages, site_config)
            sitemap_time = time.time() - sitemap_start
            total_urls = sum(len(urls) for urls in sitemaps.values())
            logger.info(
                "Generated %d sitemaps (%d total URLs) in %.3fs",
                len(sitemaps),
                total_urls,
                sitemap_time,
            )

            # Step 6: Create MODEL
            logger.info("Step 6: Creating WebsiteModel...")
            model = self._create_website_model(
                site_config=site_config,
                pages=resolved_pages,
                assets=assets,
                sitemaps=sitemaps,
            )
            logger.info("WebsiteModel created")

            # Step 7: Write MODEL to file
            logger.info("Step 7: Writing MODEL to %s...", output_path)
            write_start = time.time()
            self._write_model(model, output_path, format)
            write_time = time.time() - write_start
            file_size = output_path.stat().st_size / 1024  # KB
            logger.info("MODEL written (%.2f KB) in %.3fs", file_size, write_time)

            # Calculate statistics
            total_time = time.time() - start_time
            section_count = sum(len(p.sections) for p in resolved_pages)
            asset_count = len(assets.images) + len(assets.fonts)

            stats = {
                "pages": len(resolved_pages),
                "sections": section_count,
                "assets": asset_count,
                "sitemaps": len(sitemaps),
                "sitemap_urls": total_urls,
                "load_time": load_time,
                "resolve_time": resolve_time,
                "asset_time": asset_time,
                "sitemap_time": sitemap_time,
                "write_time": write_time,
                "total_time": total_time,
                "output_size_kb": file_size,
            }

            logger.info("=" * 80)
            logger.info("Compilation COMPLETE")
            logger.info("Total time: %.3fs", total_time)
            logger.info(
                "Pages: %d | Sections: %d | Assets: %d",
                len(resolved_pages),
                section_count,
                asset_count,
            )
            logger.info("Output: %s (%.2f KB)", output_path, file_size)
            logger.info("=" * 80)

            return CompilationResult(
                success=True,
                output_path=output_path,
                format=format,
                stats=stats,
            )

        except Exception as e:
            error_msg = f"Compilation failed: {e!s}"
            logger.error(error_msg, exc_info=True)
            errors.append(error_msg)

            return CompilationResult(
                success=False,
                output_path=output_path,
                format=format,
                errors=errors,
            )

    def compile_incremental(
        self,
        output_path: Path,
        format: Literal["json", "msgpack"] = "msgpack",
    ) -> CompilationResult:
        """Compile configs with incremental caching for performance.

        Only recompiles pages whose source files have changed since the last
        compilation. Reuses cached ResolvedPage objects for unchanged pages.

        Performance: Targets < 1s for single-page changes on typical sites.

        Args:
            output_path: Where to write the MODEL file
            format: Output format - 'msgpack' (production) or 'json' (debugging)

        Returns:
            CompilationResult with success status, statistics, and timing

        Raises:
            ValueError: If configs are invalid
            IOError: If unable to write output file

        Examples:
            >>> compiler = ModelCompiler(Path("config/myproject"))
            >>> # First compilation creates cache
            >>> result1 = compiler.compile_incremental(
            ...     output_path=Path("output/myproject.model.msgpack")
            ... )
            >>> # Subsequent compilations reuse cache
            >>> result2 = compiler.compile_incremental(
            ...     output_path=Path("output/myproject.model.msgpack")
            ... )
            >>> result2.stats["cached_pages"]  # Pages loaded from cache
            45
            >>> result2.stats["compiled_pages"]  # Pages recompiled
            5
        """
        logger.info("=" * 80)
        logger.info("Starting INCREMENTAL MODEL compilation")
        logger.info("Config directory: %s", self.config_dir)
        logger.info("Output path: %s", output_path)
        logger.info("Output format: %s", format)
        logger.info("=" * 80)

        start_time = time.time()
        errors: list[str] = []

        try:
            # Step 1: Load cache index
            logger.info("Step 1: Loading cache index...")
            cache_index = self._load_cache_index()

            # Step 2: Load and validate configs
            logger.info("Step 2: Loading configs...")
            load_start = time.time()
            site_config, pages = self._load_configs()
            load_time = time.time() - load_start
            logger.info("Loaded site config and %d pages in %.3fs", len(pages), load_time)

            # Step 3: Determine which pages need recompilation
            logger.info("Step 3: Detecting changes...")
            detect_start = time.time()
            pages_to_compile, cached_page_ids = self._get_changed_pages(pages, cache_index)
            detect_time = time.time() - detect_start
            logger.info(
                "Change detection: %d to compile, %d cached (%.3fs)",
                len(pages_to_compile),
                len(cached_page_ids),
                detect_time,
            )

            # Step 4: Load cached pages
            logger.info("Step 4: Loading %d cached pages...", len(cached_page_ids))
            cache_load_start = time.time()
            cached_pages: list[ResolvedPage] = []
            for page_id in cached_page_ids:
                cached_page = self._load_cached_page(page_id)
                if cached_page:
                    cached_pages.append(cached_page)
                else:
                    # Cache miss - find and recompile this page
                    logger.warning("Cache miss for %s - will recompile", page_id)
                    page_config = next((p for p in pages if p.page_id == page_id), None)
                    if page_config:
                        pages_to_compile.append(page_config)
            cache_load_time = time.time() - cache_load_start
            logger.info("Loaded %d cached pages in %.3fs", len(cached_pages), cache_load_time)

            # Step 5: Compile changed pages
            resolved_pages: list[ResolvedPage] = list(cached_pages)

            if pages_to_compile:
                logger.info("Step 5: Compiling %d changed pages...", len(pages_to_compile))
                resolve_start = time.time()

                # Initialize resolution engine with full page list for references
                resolver = ResolutionEngine(site_config, pages)

                # Resolve only changed pages
                for page in pages_to_compile:
                    resolved_page = resolver.resolve_page(page)
                    resolved_pages.append(resolved_page)

                    # Cache the resolved page
                    self._save_cached_page(resolved_page)

                resolve_time = time.time() - resolve_start
                logger.info("Resolved %d pages in %.3fs", len(pages_to_compile), resolve_time)
            else:
                logger.info("Step 5: No pages to compile - using cache only")
                resolve_time = 0.0

            # Step 6: Build asset manifest
            logger.info("Step 6: Building asset manifest...")
            asset_start = time.time()
            assets = self._build_asset_manifest()
            asset_time = time.time() - asset_start
            asset_count = len(assets.images) + len(assets.fonts)
            logger.info("Found %d assets in %.3fs", asset_count, asset_time)

            # Step 7: Generate sitemaps
            logger.info("Step 7: Generating sitemaps...")
            sitemap_start = time.time()
            sitemaps = self._generate_sitemaps(resolved_pages, site_config)
            sitemap_time = time.time() - sitemap_start
            total_urls = sum(len(urls) for urls in sitemaps.values())
            logger.info("Generated %d sitemaps with %d URLs", len(sitemaps), total_urls)

            # Step 8: Create WebsiteModel
            logger.info("Step 8: Creating WebsiteModel...")
            model = self._create_website_model(site_config, resolved_pages, assets, sitemaps)

            # Step 9: Write MODEL
            logger.info("Step 9: Writing MODEL to %s...", output_path)
            write_start = time.time()
            self._write_model(model, output_path, format)
            write_time = time.time() - write_start
            file_size = output_path.stat().st_size / 1024  # KB
            logger.info("MODEL written (%.2f KB) in %.3fs", file_size, write_time)

            # Step 10: Update cache index
            logger.info("Step 10: Updating cache index...")
            new_cache_index = CacheIndex(
                version="1.0",
                site_config_mtime=(self.config_dir / "site_config.yaml").stat().st_mtime,
                entries={},
            )

            pages_dir = self.config_dir / "pages"
            for page in pages:
                # Find source file for this page
                # Try exact match first, then check if stem matches page_id
                source_file = None
                for yaml_file in pages_dir.rglob("*.yaml"):
                    # Try exact stem match
                    if yaml_file.stem == page.page_id:
                        source_file = str(yaml_file.relative_to(self.config_dir))
                        break
                    # Try with path separators replaced (e.g., "blog/post-1" -> "blog-post-1")
                    if yaml_file.stem == page.page_id.replace("/", "-"):
                        source_file = str(yaml_file.relative_to(self.config_dir))
                        break

                if source_file:
                    new_cache_index.entries[page.page_id] = CacheEntry(
                        page_id=page.page_id,
                        source_file=source_file,
                        mtime=(self.config_dir / source_file).stat().st_mtime,
                        dependencies=["site_config.yaml"],
                    )

            self._save_cache_index(new_cache_index)
            logger.info("Cache index updated with %d entries", len(new_cache_index.entries))

            # Calculate statistics
            total_time = time.time() - start_time
            section_count = sum(len(p.sections) for p in resolved_pages)

            stats = {
                "pages": len(resolved_pages),
                "compiled_pages": len(pages_to_compile),
                "cached_pages": len(cached_pages),
                "sections": section_count,
                "assets": asset_count,
                "sitemaps": len(sitemaps),
                "sitemap_urls": total_urls,
                "load_time": load_time,
                "detect_time": detect_time,
                "cache_load_time": cache_load_time,
                "resolve_time": resolve_time,
                "asset_time": asset_time,
                "sitemap_time": sitemap_time,
                "write_time": write_time,
                "total_time": total_time,
                "output_size_kb": file_size,
            }

            logger.info("=" * 80)
            logger.info("Incremental compilation COMPLETE")
            logger.info("Total time: %.3fs", total_time)
            logger.info(
                "Pages: %d (%d compiled, %d cached)",
                len(resolved_pages),
                len(pages_to_compile),
                len(cached_pages),
            )
            logger.info("Sections: %d | Assets: %d", section_count, asset_count)
            logger.info("Output: %s (%.2f KB)", output_path, file_size)
            logger.info("=" * 80)

            return CompilationResult(
                success=True,
                output_path=output_path,
                format=format,
                stats=stats,
            )

        except Exception as e:
            error_msg = f"Incremental compilation failed: {e!s}"
            logger.error(error_msg, exc_info=True)
            errors.append(error_msg)

            return CompilationResult(
                success=False,
                output_path=output_path,
                format=format,
                errors=errors,
            )

    def _load_configs(self) -> tuple[SiteConfigModel, list[PageConfigFileStructure]]:
        """Load and validate site config and all pages.

        Loads site_config.yaml from config directory and all page YAML files
        from the pages/ subdirectory, including pages in collection folders.

        Returns:
            Tuple of (site_config, pages)

        Raises:
            ValueError: If configs are invalid or missing
            FileNotFoundError: If required config files don't exist

        Examples:
            >>> compiler = ModelCompiler(Path("config/myproject"))
            >>> site_config, pages = compiler._load_configs()
            >>> len(pages)
            50
        """
        import yaml

        # Load site config
        site_config_path = self.config_dir / "site_config.yaml"
        if not site_config_path.exists():
            raise FileNotFoundError(f"site_config.yaml not found in {self.config_dir}")

        logger.debug("Loading site_config.yaml from %s", site_config_path)

        # Parse YAML and validate with Pydantic
        with open(site_config_path, encoding="utf-8") as f:
            site_config_data = yaml.safe_load(f)

        site_config = SiteConfigModel.model_validate(site_config_data)
        logger.info("Loaded site config: %s", site_config.project_name)

        # Load all pages
        pages_dir = self.config_dir / "pages"
        if not pages_dir.exists():
            raise FileNotFoundError(f"pages/ directory not found in {self.config_dir}")

        logger.debug("Scanning for page configs in %s", pages_dir)
        pages = self._load_all_pages(pages_dir)
        logger.info("Loaded %d page configs", len(pages))

        return site_config, pages

    def _load_all_pages(self, pages_dir: Path) -> list[PageConfigFileStructure]:
        """Recursively load all page YAML files from pages directory.

        Scans pages/ directory and all subdirectories (including collection
        folders like blog-colllection/) for .yaml files.

        Note:
            Files that don't have a page_id field (like author reference data)
            are skipped gracefully. These files are used by ResolutionEngine
            for reference resolution but are not pages themselves.

        Args:
            pages_dir: Path to pages/ directory

        Returns:
            List of loaded and validated PageConfigFileStructure objects

        Raises:
            ValueError: If page YAML has page_id but is otherwise invalid
        """
        import yaml

        pages: list[PageConfigFileStructure] = []

        # Find all YAML files recursively
        yaml_files = list(pages_dir.rglob("*.yaml"))
        yaml_files.extend(pages_dir.rglob("*.yml"))

        logger.debug("Found %d YAML files to process", len(yaml_files))

        for yaml_file in sorted(yaml_files):
            try:
                logger.debug("Loading page config: %s", yaml_file.relative_to(pages_dir))

                with open(yaml_file, encoding="utf-8") as f:
                    page_data = yaml.safe_load(f)

                # Skip files without page_id (reference data like authors)
                if "page_id" not in page_data:
                    logger.debug(
                        "Skipping non-page file (no page_id): %s",
                        yaml_file.relative_to(pages_dir),
                    )
                    continue

                # Validate with Pydantic
                page = PageConfigFileStructure.model_validate(page_data)
                pages.append(page)

            except ValidationError as e:
                # Log validation error and raise
                logger.error(
                    "Failed to validate page config %s: %s",
                    yaml_file.relative_to(self.config_dir),
                    e,
                )
                raise ValueError(
                    f"Invalid page config: {yaml_file.relative_to(self.config_dir)}"
                ) from e

            except Exception as e:
                # Log unexpected error and raise
                logger.error(
                    "Failed to load page config %s: %s",
                    yaml_file.relative_to(self.config_dir),
                    e,
                )
                raise ValueError(
                    f"Error loading page config: {yaml_file.relative_to(self.config_dir)}"
                ) from e

        logger.info("Successfully loaded %d pages (skipped reference data files)", len(pages))
        return pages

    def _resolve_all_pages(
        self,
        resolver: ResolutionEngine,
        pages: list[PageConfigFileStructure],
    ) -> list[ResolvedPage]:
        """Resolve all pages using ResolutionEngine.

        Args:
            resolver: Initialized ResolutionEngine
            pages: List of page configs to resolve

        Returns:
            List of fully resolved pages
        """
        resolved_pages: list[ResolvedPage] = []

        for i, page in enumerate(pages, 1):
            logger.debug("Resolving page %d/%d: %s", i, len(pages), page.page_id)
            resolved_page = resolver.resolve_page(page)
            resolved_pages.append(resolved_page)

        return resolved_pages

    def _build_asset_manifest(self) -> AssetManifest:
        """Build asset registry by scanning assets directory.

        Scans for images (jpg, jpeg, png, webp, svg) and fonts (woff, woff2, ttf).

        Returns:
            AssetManifest with all discovered assets

        Examples:
            >>> compiler = ModelCompiler(Path("config/myproject"))
            >>> assets = compiler._build_asset_manifest()
            >>> len(assets.images) + len(assets.fonts)
            25
        """
        assets_dir = self.config_dir / "assets"

        # If assets directory doesn't exist, return empty manifest
        if not assets_dir.exists():
            logger.info("No assets directory found - returning empty manifest")
            return AssetManifest()

        logger.debug("Scanning assets directory: %s", assets_dir)

        # Image extensions to scan for
        image_extensions = {".jpg", ".jpeg", ".png", ".webp", ".svg"}

        # Font extensions to scan for
        font_extensions = {".woff", ".woff2", ".ttf"}

        images: list[dict[str, Any]] = []
        fonts: list[dict[str, Any]] = []

        # Scan for images
        images_dir = assets_dir / "images"
        if images_dir.exists():
            for image_file in images_dir.rglob("*"):
                if image_file.is_file() and image_file.suffix.lower() in image_extensions:
                    # Get relative path from assets directory
                    rel_path = image_file.relative_to(assets_dir)

                    # Build URL path (e.g., /assets/images/logo.png)
                    url_path = f"/assets/{rel_path.as_posix()}"

                    # Get file size
                    file_size = image_file.stat().st_size

                    images.append(
                        {
                            "path": str(rel_path),
                            "url": url_path,
                            "size": file_size,
                            "format": image_file.suffix.lstrip(".").lower(),
                        }
                    )

            logger.debug("Found %d images", len(images))

        # Scan for fonts
        fonts_dir = assets_dir / "fonts"
        if fonts_dir.exists():
            for font_file in fonts_dir.rglob("*"):
                if font_file.is_file() and font_file.suffix.lower() in font_extensions:
                    # Get relative path from assets directory
                    rel_path = font_file.relative_to(assets_dir)

                    # Build URL path (e.g., /assets/fonts/roboto.woff2)
                    url_path = f"/assets/{rel_path.as_posix()}"

                    # Get file size
                    file_size = font_file.stat().st_size

                    fonts.append(
                        {
                            "path": str(rel_path),
                            "url": url_path,
                            "size": file_size,
                            "format": font_file.suffix.lstrip(".").lower(),
                        }
                    )

            logger.debug("Found %d fonts", len(fonts))

        return AssetManifest(images=images, fonts=fonts)

    def _generate_sitemaps(
        self,
        pages: list[ResolvedPage],
        site_config: SiteConfigModel,
    ) -> dict[str, list[str]]:
        """Generate sitemap per language.

        Creates one sitemap per language with absolute URLs for all pages.

        Args:
            pages: List of resolved pages
            site_config: Site configuration

        Returns:
            Dictionary mapping language codes to lists of absolute URLs

        Note:
            TODO: Filter out noindex pages when no_index field is added to ResolvedPage.
            Currently includes all pages.

        Examples:
            >>> compiler = ModelCompiler(Path("config/myproject"))
            >>> sitemaps = compiler._generate_sitemaps(resolved_pages, site_config)
            >>> sitemaps["en"]
            ['https://example.com/', 'https://example.com/about/', ...]
        """
        # Initialize sitemaps for each language
        sitemaps: dict[str, list[str]] = {lang.code: [] for lang in site_config.languages}

        logger.debug("Generating sitemaps for %d languages", len(site_config.languages))

        # Get base URL from site_domain (same for all languages for now)
        # site_domain is an HttpUrl, convert to string and strip trailing slash
        base_url = str(site_config.site_domain).rstrip("/")

        logger.debug("Using base URL: %s", base_url)

        # Process each page
        for page in pages:
            # TODO: Skip pages with noindex when no_index field is available
            # For now, include all pages in sitemap

            logger.debug("Adding page to sitemap: %s (type: %s)", page.id, page.type)

            # Add URL for each language
            for lang_code in sitemaps.keys():
                if lang_code in page.url.path:
                    # Build absolute URL
                    path = page.url.path[lang_code]

                    # Construct absolute URL
                    # path already has leading slash from URL resolution
                    absolute_url = f"{base_url}{path}"

                    sitemaps[lang_code].append(absolute_url)

        # Log statistics
        for lang_code, urls in sitemaps.items():
            logger.debug("Sitemap %s: %d URLs", lang_code, len(urls))

        return sitemaps

    def _create_website_model(
        self,
        site_config: SiteConfigModel,
        pages: list[ResolvedPage],
        assets: AssetManifest,
        sitemaps: dict[str, list[str]],
    ) -> WebsiteModel:
        """Create complete WebsiteModel.

        Args:
            site_config: Site configuration
            pages: All resolved pages
            assets: Asset manifest
            sitemaps: Sitemaps per language

        Returns:
            Complete WebsiteModel ready for output
        """
        default_lang_code = site_config.languages[0].code

        # Create model metadata
        meta = ModelMeta(
            generated_at=datetime.now(UTC),
            generator_version="1.0.0",  # TODO: Get from __version__
            source_config=str(self.config_dir),
            languages=[lang.code for lang in site_config.languages],
            default_language=default_lang_code,
        )

        # Create website model
        model = WebsiteModel(
            meta=meta,
            site=site_config.model_dump(),
            pages=pages,
            assets=assets,
            sitemaps=sitemaps,
            navigation={},  # TODO: Resolve navigation (pending D.2.3)
        )

        return model

    def _write_model(
        self,
        model: WebsiteModel,
        output_path: Path,
        format: Literal["json", "msgpack"],
    ) -> None:
        """Write WebsiteModel to file.

        Args:
            model: WebsiteModel to write
            output_path: Output file path
            format: Output format (json or msgpack)

        Raises:
            IOError: If unable to write file
        """
        # Create output directory if needed
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format == "json":
            # Write as pretty-printed JSON
            json_data = model.model_dump_json(indent=2)
            output_path.write_text(json_data, encoding="utf-8")

        elif format == "msgpack":
            # Write as MessagePack binary
            # Use mode='json' to serialize datetime objects to ISO strings
            data = model.model_dump(mode="json")
            packed = msgpack.packb(data, use_bin_type=True)
            output_path.write_bytes(packed)

        else:
            raise ValueError(f"Unknown format: {format}")

    # =========================================================================
    # CACHE MANAGEMENT
    # =========================================================================

    def _load_cache_index(self) -> CacheIndex | None:
        """Load cache index from disk.

        Returns:
            CacheIndex if it exists and is valid, None otherwise
        """
        cache_index_path = self.cache_dir / "cache_index.json"

        if not cache_index_path.exists():
            logger.debug("No cache index found")
            return None

        try:
            cache_data = cache_index_path.read_text(encoding="utf-8")
            return CacheIndex.model_validate_json(cache_data)
        except Exception as e:
            logger.warning("Failed to load cache index: %s", e)
            return None

    def _save_cache_index(self, index: CacheIndex) -> None:
        """Save cache index to disk.

        Args:
            index: CacheIndex to save
        """
        cache_index_path = self.cache_dir / "cache_index.json"
        index.last_updated = datetime.now(UTC)

        try:
            json_data = index.model_dump_json(indent=2)
            cache_index_path.write_text(json_data, encoding="utf-8")
            logger.debug("Saved cache index with %d entries", len(index.entries))
        except Exception as e:
            logger.warning("Failed to save cache index: %s", e)

    def _load_cached_page(self, page_id: str) -> ResolvedPage | None:
        """Load a cached ResolvedPage from disk.

        Args:
            page_id: Page identifier

        Returns:
            ResolvedPage if cached version exists, None otherwise
        """
        # Create safe filename from page_id (replace / with -)
        safe_filename = page_id.replace("/", "-")
        cache_file = self.cache_dir / "pages" / f"{safe_filename}.json"

        if not cache_file.exists():
            return None

        try:
            page_data = cache_file.read_text(encoding="utf-8")
            return ResolvedPage.model_validate_json(page_data)
        except Exception as e:
            logger.warning("Failed to load cached page %s: %s", page_id, e)
            return None

    def _save_cached_page(self, page: ResolvedPage) -> None:
        """Save a ResolvedPage to cache.

        Args:
            page: ResolvedPage to cache
        """
        # Create safe filename from page_id (replace / with -)
        safe_filename = page.id.replace("/", "-")
        cache_file = self.cache_dir / "pages" / f"{safe_filename}.json"

        # Create pages directory if needed
        cache_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            json_data = page.model_dump_json(indent=2)
            cache_file.write_text(json_data, encoding="utf-8")
            logger.debug("Cached page: %s", page.id)
        except Exception as e:
            logger.warning("Failed to cache page %s: %s", page.id, e)

    def _get_changed_pages(
        self, pages: list[PageConfigFileStructure], cache_index: CacheIndex | None
    ) -> tuple[list[PageConfigFileStructure], list[str]]:
        """Determine which pages need recompilation.

        Compares current file mtimes with cached mtimes to identify changes.

        Args:
            pages: All loaded page configs
            cache_index: Existing cache index (None if no cache)

        Returns:
            Tuple of (pages_to_compile, cached_page_ids)
            - pages_to_compile: Pages that need recompilation
            - cached_page_ids: Pages that can be loaded from cache
        """
        site_config_path = self.config_dir / "site_config.yaml"

        # If no cache or site_config changed, recompile everything
        if cache_index is None:
            logger.info("No cache found - full compilation required")
            return pages, []

        site_config_mtime = site_config_path.stat().st_mtime
        if abs(site_config_mtime - cache_index.site_config_mtime) > 0.001:
            logger.info("site_config.yaml changed - full compilation required")
            return pages, []

        # Check each page for changes
        pages_to_compile: list[PageConfigFileStructure] = []
        cached_page_ids: list[str] = []

        for page in pages:
            page_id = page.page_id

            # Check if page is in cache
            if page_id not in cache_index.entries:
                logger.debug("Page %s not in cache - needs compilation", page_id)
                pages_to_compile.append(page)
                continue

            # Get cached entry
            cache_entry = cache_index.entries[page_id]
            source_path = self.config_dir / cache_entry.source_file

            # Check if source file still exists
            if not source_path.exists():
                logger.debug("Page %s source missing - needs compilation", page_id)
                pages_to_compile.append(page)
                continue

            # Check if source file modified
            current_mtime = source_path.stat().st_mtime
            if abs(current_mtime - cache_entry.mtime) > 0.001:
                logger.debug("Page %s modified - needs compilation", page_id)
                pages_to_compile.append(page)
                continue

            # Page unchanged - can use cache
            logger.debug("Page %s unchanged - using cache", page_id)
            cached_page_ids.append(page_id)

        logger.info(
            "Change detection: %d to compile, %d cached",
            len(pages_to_compile),
            len(cached_page_ids),
        )

        return pages_to_compile, cached_page_ids
