from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class IngredientItem(BaseModel):
    name: str = Field(description="Name of the ingredient as written or recognized")
    purpose_or_function: str = Field(description="Function of ingredient e.g. Preservative, Surfactant, Sweetener, Emulsifier")
    safety_level: Literal["Safe", "Caution", "Avoid"] = Field(
        description="Safety classification of this specific ingredient"
    )
    details: str = Field(description="Short explanation of health, toxicity, or skin safety implications")


class ProductSafetyReport(BaseModel):
    product_name: Optional[str] = Field(
        default=None,
        description="Detected product name, brand, or general description (e.g., 'Oatmeal Baby Wash' or 'Chocolate Cookies')"
    )
    product_category: Literal[
        "Food / Beverage",
        "Soap / Bath / Body Wash",
        "Skincare / Cosmetics",
        "Household / Cleaning",
        "Other"
    ] = Field(description="Category of the scanned product")
    
    overall_verdict: Literal["HEALTHY_SAFE", "MODERATE_CAUTION", "WARNING_UNHEALTHY"] = Field(
        description="Overall safety assessment: HEALTHY_SAFE (green), MODERATE_CAUTION (yellow), or WARNING_UNHEALTHY (red)"
    )
    verdict_headline: str = Field(
        description="A concise 1-line punchy verdict e.g. 'Safe for daily use with mild botanicals' or 'Warning: Contains high-risk harsh surfactants and endocrine disruptors'"
    )
    safety_score: int = Field(
        description="Safety score from 1 (hazardous/very poor) to 10 (cleanest/safest)",
        ge=1,
        le=10
    )
    
    child_safe: Literal["YES_SAFE", "CAUTION_ADVISED", "NO_UNSAFE"] = Field(
        description="Child safety determination"
    )
    child_safe_explanation: str = Field(
        description="Detailed pediatric toxicology reasoning explaining whether it is safe for infants, toddlers, or children, noting any allergens, respiratory/skin irritants, or choking/toxic risks"
    )
    
    key_reasons: List[str] = Field(
        description="Bullet points explaining WHY this verdict was given, summarizing the main positive and negative factors"
    )
    
    flagged_ingredients: List[str] = Field(
        default_factory=list,
        description="List of concerning, harsh, ultra-processed, or potentially toxic ingredients detected"
    )
    beneficial_ingredients: List[str] = Field(
        default_factory=list,
        description="List of wholesome, nourishing, gentle, or beneficial ingredients detected"
    )
    potential_allergens: List[str] = Field(
        default_factory=list,
        description="List of common allergens or sensitizers detected (e.g., Tree nuts, Soy, Gluten, Fragrance/Limonene/Linalool, Sulfites)"
    )
    
    ingredient_breakdown: List[IngredientItem] = Field(
        default_factory=list,
        description="List of all detected ingredients with individual safety evaluations"
    )
    
    recommendation_summary: str = Field(
        description="Actionable takeaway advice for consumers"
    )
    safer_alternatives_tip: Optional[str] = Field(
        default=None,
        description="Suggestions for safer ingredient profiles or certifications to look for (e.g. USDA Organic, EWG Verified, Fragrance-Free)"
    )
