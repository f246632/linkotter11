"""
MODEL Builder - Compilation Layer for ASTROFORGE.

This package handles the compilation of YAML configs into fully-resolved,
framework-agnostic website models (MODELs). The MODEL format is the contract
between ASTROFORGE and external framework adapters.

Architecture:
    CONFIG (YAML) → model_schema → COMPILER → MODEL (MessagePack/JSON) → ADAPTER → Website

Modules:
    model_schema: Pydantic schemas defining MODEL structure
    resolver: Reference resolution engine (Phase D.3.2)
    compiler: Compilation pipeline (Phase D.3.3)
    validators: MODEL validation and integrity checks (Phase D.3.4)
"""

from src_py.model_builder.compiler import (
    CacheEntry,
    CacheIndex,
    CompilationResult,
    ModelCompiler,
)
from src_py.model_builder.model_schema import (
    # Assets
    AssetManifest,
    # Metadata
    ModelMeta,
    # Head Tags
    ResolvedHead,
    ResolvedPage,
    # Content
    ResolvedSection,
    # URL Resolution
    ResolvedURL,
    # Complete MODEL
    WebsiteModel,
)
from src_py.model_builder.resolver import ResolutionEngine
from src_py.model_builder.validators import (
    ModelValidator,
    ValidationIssue,
    ValidationReport,
)

__all__ = [
    # MODEL Schema (D.3.1)
    "ModelMeta",
    "ResolvedURL",
    "ResolvedHead",
    "ResolvedSection",
    "ResolvedPage",
    "AssetManifest",
    "WebsiteModel",
    # Resolution Engine (D.3.2)
    "ResolutionEngine",
    # Compilation Pipeline (D.3.3)
    "ModelCompiler",
    "CompilationResult",
    "CacheEntry",
    "CacheIndex",
    # MODEL Validators (D.3.4)
    "ModelValidator",
    "ValidationReport",
    "ValidationIssue",
]

__version__ = "1.0.0"
