"""Framework adapters for ASTROFORGE-V2 WebsiteModel output.

This package provides framework-specific adapters that consume the compiled
WebsiteModel and generate production-ready website projects.

Available adapters:
    AstroAdapter: Generates Astro (astro.build) projects from WebsiteModel.

Architecture:
    WebsiteModel (compiled MODEL) → Adapter → Framework project (Astro, Next.js, …)
"""

from src_py.adapters.astro.adapter import AdapterResult, AstroAdapter

__all__ = [
    "AstroAdapter",
    "AdapterResult",
]

__version__ = "1.0.0"
