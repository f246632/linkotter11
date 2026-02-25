"""
Schema.org Catalog Scanner - Discovers ALL schema types from JSON-LD library dynamically.

This module scans the old_core/old_src_py/jsonld/ library to discover ALL 160+ Schema.org
types and their properties, making them available to the AI generation system.
"""

import json
import re
from pathlib import Path
from typing import Any

# Path to JSON-LD library
PROJECT_ROOT = Path(__file__).parent.parent.parent
JSONLD_DIR = PROJECT_ROOT / "old_core" / "old_src_py" / "jsonld" / "types"


class SchemaTypeCatalog:
    """
    Comprehensive catalog of all Schema.org types discovered from JSON-LD library.

    This replaces hardcoded business type lists with dynamic discovery.
    """

    def __init__(self) -> None:
        self.catalog: dict[str, Any] = {}
        self._scan_library()

    def _scan_library(self) -> None:
        """Scan JSON-LD library and discover all schema types."""
        if not JSONLD_DIR.exists():
            print(f"[WARNING] JSON-LD library not found at {JSONLD_DIR}")
            return

        for filepath in JSONLD_DIR.glob("*.py"):
            if filepath.name.startswith("__"):
                continue

            module_name = filepath.stem
            self._scan_module(module_name, filepath)

    def _scan_module(self, module_name: str, filepath: Path) -> None:
        """Scan a single module for schema types and their properties."""
        with open(filepath, encoding="utf-8") as f:
            content = f.read()

        # Extract all build_ methods
        build_methods = re.findall(r"def (build_\w+)\([^)]+\) -> Dict\[str, Any\]:", content)

        for method in build_methods:
            schema_type = self._extract_schema_type_from_method(method, content)
            if schema_type:
                properties = self._extract_method_parameters(method, content)

                self.catalog[schema_type] = {
                    "module": module_name,
                    "method": method,
                    "properties": properties,
                    "category": self._categorize_schema(schema_type, module_name),
                }

    def _extract_schema_type_from_method(self, method: str, content: str) -> str:
        """
        Extract the Schema.org type name from build method.

        Examples:
        - build_restaurant → Restaurant
        - build_local_business → LocalBusiness
        - build_tourist_attraction → TouristAttraction
        """
        # Find method definition and extract type hint or return value
        method_pattern = rf"def {method}\([^)]+\)[^:]*:"
        method_match = re.search(method_pattern, content)

        if not method_match:
            return ""

        # Look for type hint in the next ~500 chars after method def
        method_start = method_match.start()
        method_section = content[method_start : method_start + 1000]

        # Try to find "@type" in docstring or return statement
        type_match = re.search(r'"@type":\s*"(\w+)"', method_section)
        if type_match:
            return type_match.group(1)

        # Try to find business_type default parameter
        type_match = re.search(r'business_type:\s*str\s*=\s*"(\w+)"', method_section)
        if type_match:
            return type_match.group(1)

        # Fall back to converting method name to schema type
        # build_restaurant → Restaurant
        type_name = method.replace("build_", "")
        type_name = "".join(word.capitalize() for word in type_name.split("_"))
        return type_name

    def _extract_method_parameters(self, method: str, content: str) -> list[str]:
        """Extract parameter names from method signature."""
        # Find method definition
        method_pattern = rf"def {method}\((.*?)\) -> Dict"
        method_match = re.search(method_pattern, content, re.DOTALL)

        if not method_match:
            return []

        params_str = method_match.group(1)

        # Extract parameter names (ignore self, type hints, defaults)
        params = []
        for param in params_str.split(","):
            param = param.strip()
            if not param or param == "self":
                continue

            # Extract just the parameter name before : or =
            param_name = re.split(r"[:=]", param)[0].strip()
            if param_name:
                params.append(param_name)

        return params

    def _categorize_schema(self, schema_type: str, module_name: str) -> str:
        """Categorize schema type by domain."""
        categories = {
            "local_business": "Local Business",
            "organization": "Organization",
            "place": "Place & Location",
            "event": "Event",
            "product": "Product & Offer",
            "article": "Content",
            "creative_work": "Creative Work",
            "media": "Media",
            "entertainment": "Entertainment",
            "food": "Food & Recipe",
            "medical": "Medical & Health",
            "educational": "Education",
            "financial": "Financial",
            "legal": "Legal",
            "vehicle": "Automotive",
            "religious": "Religious",
            "civic": "Civic & Government",
        }
        return categories.get(module_name, "Other")

    def get_all_types(self) -> list[str]:
        """Get list of all discovered schema types."""
        return sorted(list(self.catalog.keys()))

    def get_type_info(self, schema_type: str) -> dict[str, Any]:
        """Get detailed information about a specific schema type."""
        result: dict[str, Any] = self.catalog.get(schema_type, {})
        return result

    def get_types_by_category(self, category: str) -> list[str]:
        """Get all schema types in a specific category."""
        return [
            schema_type
            for schema_type, info in self.catalog.items()
            if info.get("category") == category
        ]

    def get_local_business_types(self) -> list[str]:
        """Get all LocalBusiness schema types (for backward compatibility)."""
        return self.get_types_by_category("Local Business")

    def search_types(self, query: str) -> list[str]:
        """
        Search for schema types matching a query.

        Examples:
        - "restaurant" → Restaurant, FoodEstablishment
        - "medical" → Hospital, Physician, MedicalCondition
        - "museum" → Museum
        """
        query_lower = query.lower()
        matches = []

        for schema_type in self.catalog.keys():
            if query_lower in schema_type.lower():
                matches.append(schema_type)

        return sorted(matches)

    def infer_type_from_description(self, description: str) -> list[str]:
        """
        Infer appropriate schema types from a business description.

        Examples:
        - "Italian restaurant" → Restaurant, FoodEstablishment
        - "car repair shop" → AutomotiveBusiness
        - "art museum" → Museum, TouristAttraction
        """
        description_lower = description.lower()
        candidates = []

        # Define keyword mappings - ONLY use schemas that exist in the JSON-LD library
        # Available: Restaurant, FoodEstablishment, Hotel, Store, LocalBusiness,
        #            ProfessionalService, HealthAndBeautyBusiness, EntertainmentBusiness,
        #            SportsActivityLocation, Dentist, Physician, Hospital, etc.
        keyword_map = {
            # Food & Dining (use Restaurant or FoodEstablishment for all)
            "restaurant": ["Restaurant", "FoodEstablishment"],
            "cafe": ["FoodEstablishment", "LocalBusiness"],
            "coffee": ["FoodEstablishment", "LocalBusiness"],
            "bakery": ["FoodEstablishment", "LocalBusiness"],
            "bar": ["FoodEstablishment", "EntertainmentBusiness"],
            "pub": ["FoodEstablishment", "EntertainmentBusiness"],
            "brewery": ["FoodEstablishment", "LocalBusiness"],
            "winery": ["FoodEstablishment", "LocalBusiness"],
            "fast food": ["Restaurant", "FoodEstablishment"],
            "ice cream": ["FoodEstablishment", "Store"],
            "food": ["FoodEstablishment", "LocalBusiness"],
            # Lodging (only Hotel exists)
            "hotel": ["Hotel", "LocalBusiness"],
            "motel": ["Hotel", "LocalBusiness"],
            "hostel": ["Hotel", "LocalBusiness"],
            "bed and breakfast": ["Hotel", "LocalBusiness"],
            "resort": ["Hotel", "LocalBusiness"],
            "campground": ["LocalBusiness"],
            "lodging": ["Hotel", "LocalBusiness"],
            # Retail (only Store exists, use it for all retail)
            "store": ["Store", "LocalBusiness"],
            "shop": ["Store", "LocalBusiness"],
            "boutique": ["Store", "LocalBusiness"],
            "bookstore": ["Store", "LocalBusiness"],
            "grocery": ["Store", "LocalBusiness"],
            "supermarket": ["Store", "LocalBusiness"],
            "convenience": ["Store", "LocalBusiness"],
            "clothing": ["Store", "LocalBusiness"],
            "jewelry": ["Store", "LocalBusiness"],
            "florist": ["Store", "LocalBusiness"],
            "hardware": ["Store", "LocalBusiness"],
            "electronics": ["Store", "LocalBusiness"],
            "furniture": ["Store", "LocalBusiness"],
            "pet store": ["Store", "LocalBusiness"],
            "toy store": ["Store", "LocalBusiness"],
            "bike shop": ["Store", "LocalBusiness"],
            "retail": ["Store", "LocalBusiness"],
            # Health & Medical (use specific types that exist)
            "hospital": ["Hospital", "MedicalOrganization"],
            "clinic": ["MedicalOrganization", "LocalBusiness"],
            "medical": ["MedicalOrganization", "LocalBusiness"],
            "doctor": ["Physician", "MedicalOrganization"],
            "physician": ["Physician", "MedicalOrganization"],
            "dentist": ["Dentist", "MedicalOrganization"],
            "dental": ["Dentist", "MedicalOrganization"],
            "pharmacy": ["Pharmacy", "MedicalOrganization"],
            "veterinary": ["MedicalOrganization", "LocalBusiness"],
            "vet": ["MedicalOrganization", "LocalBusiness"],
            "optician": ["MedicalOrganization", "LocalBusiness"],
            "physical therapy": ["MedicalOrganization", "LocalBusiness"],
            "chiropractor": ["MedicalOrganization", "LocalBusiness"],
            # Fitness & Wellness (use SportsActivityLocation and HealthAndBeautyBusiness)
            "gym": ["SportsActivityLocation", "LocalBusiness"],
            "fitness": ["SportsActivityLocation", "LocalBusiness"],
            "yoga": ["SportsActivityLocation", "LocalBusiness"],
            "spa": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "salon": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "barber": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "massage": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "nail salon": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "tattoo": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "beauty": ["HealthAndBeautyBusiness", "LocalBusiness"],
            "wellness": ["SportsActivityLocation", "HealthAndBeautyBusiness"],
            # Automotive (no AutomotiveBusiness exists, use LocalBusiness)
            "mechanic": ["LocalBusiness"],
            "garage": ["LocalBusiness"],
            "auto repair": ["LocalBusiness"],
            "car repair": ["LocalBusiness"],
            "auto body": ["LocalBusiness"],
            "automotive": ["LocalBusiness"],
            "car wash": ["LocalBusiness"],
            "tire shop": ["Store", "LocalBusiness"],
            "auto parts": ["Store", "LocalBusiness"],
            "car dealer": ["Store", "LocalBusiness"],
            # Professional Services (only Attorney and ProfessionalService exist)
            "agency": ["ProfessionalService", "Organization"],
            "lawyer": ["Attorney", "ProfessionalService"],
            "attorney": ["Attorney", "ProfessionalService"],
            "law firm": ["Attorney", "ProfessionalService"],
            "legal": ["Attorney", "ProfessionalService"],
            "accountant": ["ProfessionalService", "LocalBusiness"],
            "accounting": ["ProfessionalService", "LocalBusiness"],
            "insurance": ["ProfessionalService", "LocalBusiness"],
            "real estate": ["ProfessionalService", "LocalBusiness"],
            "architect": ["ProfessionalService", "LocalBusiness"],
            "engineering": ["ProfessionalService", "LocalBusiness"],
            "consultant": ["ProfessionalService", "Organization"],
            "consulting": ["ProfessionalService", "Organization"],
            "marketing": ["ProfessionalService", "Organization"],
            "advertising": ["ProfessionalService", "Organization"],
            "software": ["ProfessionalService", "Organization"],
            "technology": ["ProfessionalService", "Organization"],
            "it services": ["ProfessionalService", "Organization"],
            # Financial (use ProfessionalService and Organization)
            "bank": ["Organization", "LocalBusiness"],
            "credit union": ["Organization", "LocalBusiness"],
            "financial": ["ProfessionalService", "Organization"],
            "investment": ["ProfessionalService", "Organization"],
            # Entertainment & Arts (only EntertainmentBusiness exists)
            "museum": ["EntertainmentBusiness", "LocalBusiness"],
            "art gallery": ["EntertainmentBusiness", "LocalBusiness"],
            "gallery": ["EntertainmentBusiness", "LocalBusiness"],
            "theater": ["EntertainmentBusiness", "LocalBusiness"],
            "theatre": ["EntertainmentBusiness", "LocalBusiness"],
            "cinema": ["EntertainmentBusiness", "LocalBusiness"],
            "movie theater": ["EntertainmentBusiness", "LocalBusiness"],
            "bowling": ["SportsActivityLocation", "EntertainmentBusiness"],
            "casino": ["EntertainmentBusiness", "LocalBusiness"],
            "night club": ["EntertainmentBusiness", "LocalBusiness"],
            "club": ["EntertainmentBusiness", "LocalBusiness"],
            "comedy club": ["EntertainmentBusiness", "LocalBusiness"],
            "aquarium": ["EntertainmentBusiness", "LocalBusiness"],
            "zoo": ["EntertainmentBusiness", "LocalBusiness"],
            "amusement park": ["EntertainmentBusiness", "LocalBusiness"],
            "stadium": ["SportsActivityLocation", "EntertainmentBusiness"],
            "arena": ["SportsActivityLocation", "EntertainmentBusiness"],
            # Education (School and CollegeOrUniversity exist)
            "school": ["School", "EducationalOrganization"],
            "university": ["CollegeOrUniversity", "EducationalOrganization"],
            "college": ["CollegeOrUniversity", "EducationalOrganization"],
            "education": ["EducationalOrganization", "Organization"],
            "preschool": ["School", "EducationalOrganization"],
            "daycare": ["LocalBusiness"],
            "tutoring": ["EducationalOrganization", "LocalBusiness"],
            # Religious (Church, HinduTemple, BuddhistTemple exist)
            "church": ["Church", "LocalBusiness"],
            "synagogue": ["LocalBusiness"],
            "mosque": ["LocalBusiness"],
            "temple": ["BuddhistTemple", "HinduTemple"],
            "chapel": ["Church", "LocalBusiness"],
            "worship": ["Church", "LocalBusiness"],
            "religious": ["Organization", "LocalBusiness"],
            # Civic & Government (use GovernmentOrganization and CivicStructure)
            "library": ["Library", "LocalBusiness"],
            "post office": ["GovernmentOrganization", "CivicStructure"],
            "fire station": ["CivicStructure", "LocalBusiness"],
            "police": ["CivicStructure", "LocalBusiness"],
            "city hall": ["GovernmentOrganization", "CivicStructure"],
            "courthouse": ["GovernmentOrganization", "CivicStructure"],
            "government": ["GovernmentOrganization", "Organization"],
            # Other Services (use LocalBusiness for all)
            "laundry": ["LocalBusiness"],
            "dry clean": ["LocalBusiness"],
            "moving": ["LocalBusiness"],
            "locksmith": ["LocalBusiness"],
            "plumber": ["LocalBusiness"],
            "plumbing": ["LocalBusiness"],
            "electrician": ["LocalBusiness"],
            "electrical": ["LocalBusiness"],
            "hvac": ["LocalBusiness"],
            "roofing": ["LocalBusiness"],
            "landscaping": ["LocalBusiness"],
            "cleaning": ["LocalBusiness"],
            "storage": ["LocalBusiness"],
            "rv park": ["Hotel", "LocalBusiness"],
            "travel": ["LocalBusiness"],
            "transportation": ["LocalBusiness"],
            # Media & Broadcasting (use Organization)
            "radio": ["Organization"],
            "television": ["Organization"],
            "newspaper": ["Organization"],
            "media": ["Organization"],
            "publishing": ["Organization"],
            # Non-profit & Organizations (use Organization)
            "non-profit": ["Organization"],
            "nonprofit": ["Organization"],
            "ngo": ["Organization"],
            "charity": ["Organization"],
            "foundation": ["Organization"],
            "association": ["Organization"],
        }

        # Use word boundary matching to avoid false positives
        # (e.g., "barber" shouldn't match "bar")
        import re

        for keyword, types in keyword_map.items():
            # Create regex pattern with word boundaries
            pattern = r"\b" + re.escape(keyword) + r"\b"
            if re.search(pattern, description_lower):
                for schema_type in types:
                    if schema_type in self.catalog:
                        candidates.append(schema_type)

        # If no matches, default to LocalBusiness
        if not candidates:
            candidates = ["LocalBusiness"]

        return list(set(candidates))  # Remove duplicates

    def get_catalog_summary(self) -> dict[str, Any]:
        """Get summary statistics of the catalog."""
        categories: dict[str, list[str]] = {}
        for schema_type, info in self.catalog.items():
            category = info.get("category", "Other")
            if category not in categories:
                categories[category] = []
            categories[category].append(schema_type)

        return {
            "total_types": len(self.catalog),
            "categories": {cat: len(types) for cat, types in categories.items()},
            "sample_types": self.get_all_types()[:20],
        }

    def to_json(self) -> str:
        """Export catalog as JSON for MCP resources."""
        return json.dumps(
            {"catalog": self.catalog, "summary": self.get_catalog_summary()}, indent=2
        )


# Global instance
_catalog_instance: SchemaTypeCatalog | None = None


def get_catalog() -> SchemaTypeCatalog:
    """Get the singleton catalog instance."""
    global _catalog_instance
    if _catalog_instance is None:
        _catalog_instance = SchemaTypeCatalog()
    return _catalog_instance


# Convenient accessors
def get_all_schema_types() -> list[str]:
    """Get list of ALL schema types (160+)."""
    return get_catalog().get_all_types()


def search_schema_types(query: str) -> list[str]:
    """Search for schema types matching a query."""
    return get_catalog().search_types(query)


def infer_schema_types(description: str) -> list[str]:
    """Infer schema types from business description."""
    return get_catalog().infer_type_from_description(description)


if __name__ == "__main__":
    # Test the catalog
    catalog = get_catalog()
    print(f"✅ Discovered {len(catalog.get_all_types())} schema types")
    print(f"\nSample types: {', '.join(catalog.get_all_types()[:10])}")
    print(f"\nLocal Business types: {len(catalog.get_local_business_types())}")
    print(f"Sample: {', '.join(catalog.get_local_business_types()[:5])}")

    print(f"\nSearch 'restaurant': {catalog.search_types('restaurant')}")
    print(
        f"Infer 'Italian restaurant': {catalog.infer_type_from_description('Italian restaurant')}"
    )
    print(f"Infer 'car mechanic': {catalog.infer_type_from_description('car mechanic')}")
    print(f"Infer 'art museum': {catalog.infer_type_from_description('art museum')}")
