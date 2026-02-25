"""Recipe and Job Posting Schema Models.

This module provides Pydantic models for recipe showcases and job listings with
comprehensive Schema.org markup. These sections generate structured data that
enables Google's recipe cards, job search integration, rich snippets with cooking
times, salary ranges, and enhanced visibility in specialized searches.

Schema.org Types Generated:
    Recipe: Cooking recipes with full instructions and nutrition
        - Required: name, image, author or publisher
        - Recommended: prepTime, cookTime, recipeYield, recipeInstructions
        - Optional: nutrition, aggregateRating, recipeCategory, recipeCuisine

    NutritionInformation: Detailed nutrition facts
        - Properties: calories, fatContent, proteinContent, carbohydrateContent

    HowToStep: Step-by-step cooking instructions
        - Properties: text, image, name

    JobPosting: Employment opportunities with salary and requirements
        - Required: title, description, datePosted, hiringOrganization
        - Recommended: baseSalary, jobLocation, employmentType
        - Optional: validThrough, educationRequirements, experienceRequirements

    MonetaryAmount: Salary specifications
        - Properties: minValue, maxValue, currency, unitText (HOUR, MONTH, YEAR)

Rich Results in Google:
    Recipe sections enable:
        - Recipe cards with images, ratings, cooking times
        - "Recipes" carousel in search results
        - Nutrition information display
        - Step-by-step instructions
        - Voice-guided cooking (Google Assistant)

    Job posting sections enable:
        - Google for Jobs integration
        - Job search cards with salary and location
        - Company logo and information
        - "Apply" buttons in search results
        - Job filtering by salary, location, type

SEO Benefits:
    Recipes:
        - 35-40% higher CTR for recipe rich results
        - Voice search optimization for "how to cook X"
        - Featured snippets for cooking queries
        - Pinterest and social media optimization

    Jobs:
        - Direct integration with Google Jobs search
        - Higher visibility than standard job boards
        - Reduced recruitment advertising costs
        - Better candidate quality through detailed listings

Example JSON-LD Output:
    Recipe::
        ```json
        {
          "@context": "https://schema.org",
          "@type": "Recipe",
          "name": "Classic Chocolate Chip Cookies",
          "author": "Chef Maria",
          "image": "https://example.com/cookies.jpg",
          "prepTime": "PT15M",
          "cookTime": "PT12M",
          "recipeYield": "24 cookies",
          "recipeIngredient": ["2 cups flour", "1 cup sugar"],
          "recipeInstructions": [
            {
              "@type": "HowToStep",
              "text": "Preheat oven to 350°F"
            }
          ],
          "nutrition": {
            "@type": "NutritionInformation",
            "calories": "150 calories"
          }
        }
        ```

    JobPosting::
        ```json
        {
          "@context": "https://schema.org",
          "@type": "JobPosting",
          "title": "Senior Python Developer",
          "description": "We're looking for an experienced Python developer",
          "datePosted": "2026-01-15",
          "hiringOrganization": {
            "@type": "Organization",
            "name": "Tech Corp"
          },
          "baseSalary": {
            "@type": "MonetaryAmount",
            "minValue": 80000,
            "maxValue": 120000,
            "currency": "EUR"
          }
        }
        ```

Testing Requirements:
    Recipes:
        - Use ISO 8601 duration format (PT15M, PT1H30M)
        - High-quality images (1200x900px minimum)
        - Complete ingredient lists
        - Step-by-step instructions

    Jobs:
        - Valid datePosted (ISO format: YYYY-MM-DD)
        - Clear salary ranges with currency
        - Detailed job descriptions
        - Update validThrough when posting expires

Python Features:
    - Modern type hints with Literal for enums
    - Pydantic Field validation for required properties
    - Nested models for complex nutrition and salary data
    - ISO 8601 time duration support

See Also:
    - Google Recipe markup: https://developers.google.com/search/docs/data-types/recipe
    - Google JobPosting markup: https://developers.google.com/search/docs/data-types/job-posting
    - Schema.org Recipe: https://schema.org/Recipe
    - Schema.org JobPosting: https://schema.org/JobPosting
"""

from typing import Literal

from pydantic import BaseModel, Field

from ..base import BaseSectionContent

# =============================================================================
# RECIPE SCHEMA MODELS
# =============================================================================


class NutritionModel(BaseModel):
    """
    Nutrition information (Schema.org: NutritionInformation).

    Attributes:
        calories: Calorie count
        fat_content: Fat content
        protein_content: Protein content
        carbohydrate_content: Carbohydrate content
        fiber_content: Fiber content
    """

    calories: str | None = None
    fat_content: str | None = None
    protein_content: str | None = None
    carbohydrate_content: str | None = None
    fiber_content: str | None = None


class RecipeIngredientModel(BaseModel):
    """
    Recipe ingredient.

    Attributes:
        name: Ingredient name (required)
        quantity: Amount of ingredient
        unit: Unit of measurement
    """

    name: str
    quantity: str | None = None
    unit: str | None = None


class RecipeStepModel(BaseModel):
    """
    Recipe step (Schema.org: HowToStep).

    Attributes:
        text: Step instruction (required)
        image: Step image path
        tip: Optional cooking tip
    """

    text: str
    image: str | None = None
    tip: str | None = None


class RecipeModel(BaseModel):
    """
    Individual recipe (Schema.org: Recipe).

    Comprehensive recipe definition with all Schema.org Recipe fields.

    Attributes:
        name: Recipe name (required)
        slug: URL-safe identifier (required)
        description: Recipe description (required)
        image_src: Recipe photo (required)
        image_alt: Photo alt text
        prep_time: Prep time in ISO 8601 format (e.g., "PT30M")
        cook_time: Cook time in ISO 8601 format
        total_time: Total time in ISO 8601 format
        recipe_yield: Servings (e.g., "4 servings")
        ingredients: List of ingredients
        instructions: List of cooking steps
        nutrition: Nutrition information
        suitable_for_diet: Diet types (VegetarianDiet, VeganDiet, etc.)
        aggregate_rating: Average rating
        review_count: Number of reviews
        recipe_category: Category (Dinner, Dessert, etc.)
        recipe_cuisine: Cuisine type (Italian, Mexican, etc.)
    """

    name: str
    slug: str
    description: str
    image_src: str
    image_alt: str | None = None
    prep_time: str | None = None
    cook_time: str | None = None
    total_time: str | None = None
    recipe_yield: str | None = None
    ingredients: list[RecipeIngredientModel] = Field(default_factory=list)
    instructions: list[RecipeStepModel] = Field(default_factory=list)
    nutrition: NutritionModel | None = None
    suitable_for_diet: list[str] = Field(default_factory=list)
    aggregate_rating: float | None = None
    review_count: int | None = None
    recipe_category: str | None = None
    recipe_cuisine: str | None = None


class RecipeShowcaseSectionContentModel(BaseSectionContent):
    """
    Recipe showcase section.

    Schema.org mapping: ItemList of Recipe

    Attributes:
        title: Section title
        subtitle: Section subtitle
        recipes: List of recipes to display
    """

    title: str | None = None
    subtitle: str | None = None
    recipes: list[RecipeModel] = Field(default_factory=list)


# =============================================================================
# JOB POSTING SCHEMA MODELS
# =============================================================================


class JobSalaryModel(BaseModel):
    """
    Salary specification (Schema.org: MonetaryAmount).

    Attributes:
        min_value: Minimum salary
        max_value: Maximum salary
        currency: Currency code
        unit_text: Payment period (HOUR, DAY, WEEK, MONTH, YEAR)
    """

    min_value: float | None = None
    max_value: float | None = None
    currency: str = "EUR"
    unit_text: Literal["HOUR", "DAY", "WEEK", "MONTH", "YEAR"] = "YEAR"


class JobPostingModel(BaseModel):
    """
    Job posting (Schema.org: JobPosting).

    Comprehensive job posting with all Schema.org JobPosting fields.

    Attributes:
        title: Job title (required)
        slug: URL-safe identifier (required)
        description: Job description (required)
        hiring_organization: Company name (required)
        organization_logo: Company logo path
        job_location: Physical location
        job_location_type: Remote, onsite, or hybrid
        employment_type: Full-time, part-time, contract, etc.
        salary: Salary information
        education_requirements: Required education
        experience_requirements: Required experience
        skills: Required skills
        responsibilities: Job responsibilities
        qualifications: Required qualifications
        benefits: Job benefits
        date_posted: Posting date in ISO format (required)
        valid_through: Expiration date in ISO format
        application_url: URL to apply
    """

    title: str
    slug: str
    description: str
    hiring_organization: str
    organization_logo: str | None = None
    job_location: str | None = None
    job_location_type: Literal["TELECOMMUTE", "ONSITE", "HYBRID"] = "ONSITE"
    employment_type: list[Literal["FULL_TIME", "PART_TIME", "CONTRACT", "TEMPORARY", "INTERN"]] = (
        Field(default_factory=list)
    )
    salary: JobSalaryModel | None = None
    education_requirements: str | None = None
    experience_requirements: str | None = None
    skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    benefits: list[str] = Field(default_factory=list)
    date_posted: str
    valid_through: str | None = None
    application_url: str | None = None


class JobListingSectionContentModel(BaseSectionContent):
    """
    Job listing section.

    Schema.org mapping: ItemList of JobPosting

    Attributes:
        title: Section title
        subtitle: Section subtitle
        jobs: List of job postings to display
    """

    title: str | None = None
    subtitle: str | None = None
    jobs: list[JobPostingModel] = Field(default_factory=list)
