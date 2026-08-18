import base64
import json
import os
from io import BytesIO
from typing import Optional, Tuple
from PIL import Image
from dotenv import load_dotenv

# Load local environment variables if available
load_dotenv()

from models import ProductSafetyReport


SYSTEM_PROMPT = """You are an elite Toxicologist, Pediatric Safety Specialist, and Food & Cosmetic Chemistry Expert.
Your task is to examine an image of a food, beverage, soap, body wash, cosmetic, or household product ingredient label, and produce a meticulous, scientifically grounded safety assessment.

Follow these evaluation guidelines:
1. INGREDIENT EXTRACTION: Transcribe and evaluate all identifiable ingredients from the label.
2. OVERALL VERDICT:
   - "HEALTHY_SAFE": Clean, natural, minimally processed, or benign ingredients with high safety margins.
   - "MODERATE_CAUTION": Mostly safe, but contains moderate irritants, high sugars/salts, moderate allergens, or mild preservatives.
   - "WARNING_UNHEALTHY": Contains known hazardous chemicals, endocrine disruptors, harsh surfactants (e.g., SLS/SLES without balance), parabens, phthalates/synthetic fragrances, formaldehyde releasers, carcinogenic contaminants (e.g., 1,4-dioxane precursors, PEG risks), high artificial dyes (Red 40, Yellow 5), hydrogenated oils, or excessive ultra-processed chemical additives.
3. CHILD SAFETY:
   - Assess through pediatric toxicology standards. Children and infants have thinner skin, immature detox pathways, higher respiratory vulnerability, and greater chemical absorption.
   - Flag artificial dyes linked to hyperactivity, harsh sulfates, strong fragrance allergens (linalool, limonene, benzyl alcohol in leave-on products for infants), micro-choking risks, or toxic preservatives.
   - Assign "YES_SAFE", "CAUTION_ADVISED", or "NO_UNSAFE" and give an evidence-based explanation.
4. KEY REASONS: Provide punchy, clear bullet points explaining WHY the verdict was given, contrasting positive clean ingredients against flagged ingredients.
5. INGREDIENT BREAKDOWN: For each detected ingredient, state its function (e.g. Surfactant, Humectant, Preservative, Sweetener, Flavor Enhancer), risk level ("Safe", "Caution", "Avoid"), and a concise safety explanation.
6. PRACTICAL RECOMMENDATIONS: Provide constructive advice and suggest safer alternatives if applicable.

If the image is blurry or not an ingredient label, still do your best to detect any readable text, or return a report noting the uncertainty."""


def get_gemini_client(api_key: Optional[str] = None):
    """Initialize and return the Google GenAI client."""
    from google import genai
    
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError(
            "Gemini API Key is missing. Please provide it in the sidebar or set the GEMINI_API_KEY environment variable."
        )
    
    return genai.Client(api_key=key)


def image_to_base64_and_mime(image_input) -> Tuple[str, str]:
    """Convert a Streamlit UploadedFile, Camera input, or PIL Image to base64 and mime type."""
    if isinstance(image_input, Image.Image):
        buffered = BytesIO()
        image_input.save(buffered, format="JPEG", quality=90)
        img_bytes = buffered.getvalue()
        mime_type = "image/jpeg"
    elif hasattr(image_input, "getvalue"):  # Streamlit UploadedFile / CameraInput
        img_bytes = image_input.getvalue()
        mime_type = getattr(image_input, "type", "image/jpeg") or "image/jpeg"
    elif isinstance(image_input, (bytes, bytearray)):
        img_bytes = image_input
        mime_type = "image/jpeg"
    else:
        raise ValueError(f"Unsupported image input type: {type(image_input)}")

    b64_str = base64.b64encode(img_bytes).decode("utf-8")
    return b64_str, mime_type


def analyze_ingredient_image(
    image_input,
    api_key: Optional[str] = None,
    model_name: str = "gemini-3.6-flash",
    strictness: str = "Standard",
) -> ProductSafetyReport:
    """
    Analyze an ingredient label image using Google GenAI SDK and return a structured ProductSafetyReport.
    Includes automatic model fallbacks for latest Gemini 3 series models.
    """
    client = get_gemini_client(api_key)
    b64_data, mime_type = image_to_base64_and_mime(image_input)

    user_instructions = f"""Please inspect this photo of a product ingredient label thoroughly.
Evaluation mode: {strictness}.
Act as a Toxicologist and Ingredient Safety Expert. Provide a comprehensive safety audit, overall health rating, child-safety evaluation, and bullet points explaining why."""

    schema = ProductSafetyReport.model_json_schema()

    # Candidate models to try in priority order
    candidate_models = [model_name, "gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro-preview"]
    # Remove duplicates while preserving order
    seen = set()
    models_to_try = [m for m in candidate_models if not (m in seen or seen.add(m))]

    last_error = None
    for model in models_to_try:
        try:
            # First try client.interactions.create (Interactions API)
            interaction = client.interactions.create(
                model=model,
                input=[
                    {"type": "text", "text": f"{SYSTEM_PROMPT}\n\n{user_instructions}"},
                    {
                        "type": "image",
                        "data": b64_data,
                        "mime_type": mime_type,
                    },
                ],
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": schema,
                },
            )
            raw_text = interaction.output_text
            if raw_text:
                return ProductSafetyReport.model_validate_json(raw_text)
        except Exception as e1:
            # If interactions API fails, try generate_content fallback on this model
            try:
                from google.genai import types
                response = client.models.generate_content(
                    model=model,
                    contents=[
                        types.Part.from_bytes(
                            data=base64.b64decode(b64_data),
                            mime_type=mime_type
                        ),
                        f"{SYSTEM_PROMPT}\n\n{user_instructions}\n\nYou MUST respond strictly in valid JSON matching this schema:\n{json.dumps(schema)}"
                    ],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=ProductSafetyReport,
                    )
                )
                if response.text:
                    clean_text = response.text.strip()
                    if clean_text.startswith("```json"):
                        clean_text = clean_text[7:]
                    if clean_text.endswith("```"):
                        clean_text = clean_text[:-3]
                    return ProductSafetyReport.model_validate_json(clean_text.strip())
            except Exception as e2:
                last_error = f"Model {model} failed: {e1} | generate_content fallback: {e2}"
                continue

    raise RuntimeError(f"Failed to analyze ingredient label with all attempted Gemini models. Last error: {last_error}")
