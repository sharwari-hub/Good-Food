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
Your task is to examine an image of a food, beverage, soap, body wash, cosmetic, or household product ingredient label, and produce a meticulous, scientifically grounded safety assessment evaluated against international safety benchmarks:
- 🇮🇳 INDIAN STANDARDS: FSSAI (Food Safety and Standards Authority of India) & BIS (Bureau of Indian Standards), including INS numbering (e.g. INS 102, INS 110, INS 621, INS 319).
- 🇺🇸 US STANDARDS: FDA (Food and Drug Administration) CFR titles, CIR (Cosmetic Ingredient Review), and EWG standards.
- 🇪🇺 EUROPEAN UNION: EFSA (European Food Safety Authority) & EU Cosmetics Regulation (EC No 1223/2009) — noting E-numbers and EU-banned/restricted chemicals (e.g. Southampton Six warning colors, banned endocrine disruptors, banned antibacterial agents like Triclosan in wash products).

Follow these evaluation guidelines:
1. INGREDIENT EXTRACTION: Transcribe and evaluate all identifiable ingredients from the label. Recognize both common chemical names and INS / E-numbers.
2. OVERALL VERDICT:
   - "HEALTHY_SAFE": Clean, whole-food, or gentle botanical ingredients with high safety margins across FSSAI, FDA, and EU standards.
   - "MODERATE_CAUTION": Mostly safe, but contains moderate irritants, high sugars/salts, moderate allergens, or synthetic preservatives.
   - "WARNING_UNHEALTHY": Contains known hazardous chemicals, endocrine disruptors, harsh surfactants (e.g., unbuffered SLS/SLES), parabens, phthalates/synthetic fragrances, formaldehyde releasers, carcinogenic contaminants (e.g., 1,4-dioxane precursors, PEG risks), synthetic azo dyes (Red 40 / INS 129, Yellow 5 / INS 102 / Tartrazine), hydrogenated oils, TBHQ (INS 319), or excessive ultra-processed chemical additives.
3. CHILD SAFETY:
   - Assess through pediatric toxicology standards. Children and infants have thinner skin barrier, developing metabolic/detox pathways, higher gut permeability, and greater chemical sensitivity.
   - Flag synthetic food dyes linked to hyperactivity/ADHD, harsh sulfates, strong fragrance allergens, micro-choking risks, or toxic preservatives.
   - Assign "YES_SAFE", "CAUTION_ADVISED", or "NO_UNSAFE" with clear pediatric toxicology reasoning.
4. KEY REASONS: Provide punchy, clear bullet points explaining WHY the verdict was given, contrasting positive clean ingredients against flagged ingredients and noting any relevant Indian FSSAI, US FDA, or EU warnings.
5. INGREDIENT BREAKDOWN: For each detected ingredient, state its function (e.g. Surfactant, Humectant, Preservative, Sweetener, Flavor Enhancer), risk level ("Safe", "Caution", "Avoid"), and a concise safety explanation with relevant INS/E numbers if present.
6. PRACTICAL RECOMMENDATIONS: Provide constructive consumer advice and suggest healthier alternatives.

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
    strictness: str = "Standard (Global FSSAI, US FDA & EU)",
) -> ProductSafetyReport:
    """
    Analyze an ingredient label image using Google GenAI SDK and return a structured ProductSafetyReport.
    Includes automatic model fallbacks for latest Gemini 3 series models.
    """
    client = get_gemini_client(api_key)
    b64_data, mime_type = image_to_base64_and_mime(image_input)

    user_instructions = f"""Please inspect this photo of a product ingredient label thoroughly.
Regulatory standard focus: {strictness}.
Act as a Toxicologist and Ingredient Safety Expert. Provide a comprehensive safety audit, overall health rating, child-safety evaluation, and bullet points explaining why."""

    schema = ProductSafetyReport.model_json_schema()

    # Candidate models to try in priority order
    candidate_models = [model_name, "gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro-preview"]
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
            # Fallback to generate_content on this model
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

    raise RuntimeError(f"Failed to analyze ingredient label with Gemini: {last_error}")
