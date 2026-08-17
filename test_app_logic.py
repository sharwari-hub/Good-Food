import json
from models import ProductSafetyReport, IngredientItem

def test_models():
    sample_data = {
        "product_name": "Ultra Gentle Baby Soap",
        "product_category": "Soap / Bath / Body Wash",
        "overall_verdict": "HEALTHY_SAFE",
        "verdict_headline": "Safe, gentle and non-irritating for sensitive skin",
        "safety_score": 9,
        "child_safe": "YES_SAFE",
        "child_safe_explanation": "Formulated with mild oat lipids and glucoside surfactants. Free of sulfates, parabens, and synthetic fragrance.",
        "key_reasons": [
            "Contains soothing colloidal oatmeal and aloe vera.",
            "Uses gentle plant-derived coco-glucoside rather than harsh SLS.",
            "Free from synthetic dyes, formaldehyde releasers, and harsh preservatives."
        ],
        "flagged_ingredients": [],
        "beneficial_ingredients": ["Colloidal Oatmeal", "Aloe Barbadensis Leaf Juice", "Calendula"],
        "potential_allergens": ["Calendula (Asteraceae family)"],
        "ingredient_breakdown": [
            {
                "name": "Colloidal Oatmeal",
                "purpose_or_function": "Skin protectant / anti-inflammatory",
                "safety_level": "Safe",
                "details": "Soothes irritated skin and supports skin barrier."
            },
            {
                "name": "Coco-Glucoside",
                "purpose_or_function": "Mild surfactant",
                "safety_level": "Safe",
                "details": "Non-ionic gentle cleanser safe for baby skin."
            }
        ],
        "recommendation_summary": "Excellent clean formula suitable for newborns and sensitive skin.",
        "safer_alternatives_tip": "Already represents top-tier clean formulation standards."
    }

    report = ProductSafetyReport.model_validate(sample_data)
    assert report.safety_score == 9
    assert report.child_safe == "YES_SAFE"
    assert len(report.key_reasons) == 3
    print("[SUCCESS] Pydantic model validation test passed successfully!")

if __name__ == "__main__":
    test_models()
