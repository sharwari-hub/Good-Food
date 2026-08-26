import json
import os
import streamlit as st
from PIL import Image
from dotenv import load_dotenv

from models import ProductSafetyReport
from analyzer import analyze_ingredient_image

load_dotenv()

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="Good Food | AI Ingredient Safety Expert",
    page_icon="🥗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern, aesthetic design
st.markdown("""
<style>
    /* Global Styles & Typography */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Header Section */
    .hero-container {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 20px;
        color: white;
        border: 1px solid #334155;
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        margin-bottom: 6px;
        color: #F8FAFC;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1.02rem;
        color: #94A3B8;
        margin-bottom: 0;
        line-height: 1.5;
    }
    
    /* Verdict Cards */
    .verdict-card {
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 20px;
        border: 1px solid transparent;
        transition: all 0.2s ease-in-out;
    }
    .verdict-healthy {
        background: #F0FDF4;
        border-color: #86EFAC;
        color: #14532D;
    }
    .verdict-caution {
        background: #FFFBEB;
        border-color: #FDE68A;
        color: #78350F;
    }
    .verdict-warning {
        background: #FEF2F2;
        border-color: #FECACA;
        color: #7F1D1D;
    }
    
    /* Child Safety Banner */
    .child-safe-box {
        border-radius: 12px;
        padding: 16px 20px;
        margin: 16px 0;
        border-left: 5px solid;
    }
    .child-yes {
        background: #ECFDF5;
        border-left-color: #10B981;
        color: #065F46;
    }
    .child-caution {
        background: #FFFBEB;
        border-left-color: #F59E0B;
        color: #92400E;
    }
    .child-no {
        background: #FEF2F2;
        border-left-color: #EF4444;
        color: #991B1B;
    }
    
    /* Tag Pills */
    .badge-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        margin: 3px 4px 3px 0;
    }
    .badge-safe {
        background-color: #DCFCE7;
        color: #15803D;
        border: 1px solid #BBF7D0;
    }
    .badge-caution {
        background-color: #FEF3C7;
        color: #B45309;
        border: 1px solid #FDE68A;
    }
    .badge-avoid {
        background-color: #FEE2E2;
        color: #B91C1C;
        border: 1px solid #FECACA;
    }
    .badge-allergen {
        background-color: #EDE9FE;
        color: #6D28D9;
        border: 1px solid #DDD6FE;
    }
    
    /* Stat Metric Box */
    .metric-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .metric-num {
        font-size: 2rem;
        font-weight: 800;
        color: #0F172A;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Custom Reason Bullet */
    .reason-item {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 8px;
        display: flex;
        align-items: flex-start;
        gap: 12px;
        font-size: 0.95rem;
        line-height: 1.5;
        color: #1E293B;
    }
    
    /* Camera Control Box */
    .camera-control-box {
        background: #F1F5F9;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 16px;
        border: 1px solid #CBD5E1;
    }
</style>
""", unsafe_allow_html=True)


def get_configured_api_key():
    """Retrieve API key from session state, environment, or Streamlit secrets safely."""
    if st.session_state.get("gemini_api_key"):
        return str(st.session_state["gemini_api_key"]).strip()
    
    env_key = os.environ.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()
    
    try:
        if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets:
            sec_key = str(st.secrets["GEMINI_API_KEY"]).strip()
            if sec_key:
                return sec_key
    except Exception:
        pass

    return None


active_key = get_configured_api_key()

# Sidebar Controls
with st.sidebar:
    st.markdown("### ⚙️ Scanner Settings")
    st.caption("👤 **Operator:** AGENT S")
    
    sidebar_api_key = st.text_input(
        "Gemini API Key",
        type="password",
        value=active_key or "",
        help="Get a free Gemini API key from https://aistudio.google.com/",
        placeholder="AIzaSy...",
        key="sidebar_key_field"
    )
    if sidebar_api_key:
        clean_k = sidebar_api_key.strip()
        st.session_state.gemini_api_key = clean_k
        os.environ["GEMINI_API_KEY"] = clean_k
        active_key = clean_k

    model_option = st.selectbox(
        "Gemini Multimodal Model",
        options=["gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro-preview"],
        index=0,
        help="Gemini 3.6 Flash is Google's latest multimodal vision model for ingredient OCR and toxicology reasoning."
    )
    
    regulatory_standard = st.selectbox(
        "Regulatory Safety Standards",
        options=[
            "🌐 Global Multi-Standard (FSSAI, US FDA & EU EFSA)",
            "🇮🇳 Indian Standards (FSSAI & BIS / Ayush)",
            "🇪🇺 European Union (EU EFSA & EC 1223/2009 - Strictest)",
            "🇺🇸 US Standards (FDA, CIR & EWG)"
        ],
        index=0,
        help="Select which food and chemical safety authority standards the AI should benchmark against."
    )
    
    strictness_mode = st.radio(
        "Evaluation Mode",
        options=["Standard", "Pediatric & Baby Safe", "Clean / Non-Toxic Only"],
        index=0,
        help="Adjusts sensitivity of chemical flags and allergen detection."
    )
    
    st.markdown("---")
    st.markdown("""
    **Regulatory Benchmarks:**
    - **🇮🇳 India:** FSSAI & BIS standards with INS numbering (e.g. INS 102, INS 319, INS 621).
    - **🇺🇸 US:** FDA CFR regulations, GRAS status & CIR cosmetic safety.
    - **🇪🇺 EU:** European Commission EC 1223/2009 & EFSA (E-numbers & Southampton Six warnings).
    """)


# Main Header
st.markdown("""
<div class="hero-container">
    <div class="hero-title">🥗 Good Food: Ingredient Safety Expert</div>
    <div class="hero-subtitle">Capture any food, beverage, or soap ingredient label with your camera. Instantly receive an expert toxicology breakdown, child-safety rating, and health verdict.</div>
</div>
""", unsafe_allow_html=True)


# Prominent API Key Setup Card on Main Page if missing
if not active_key:
    with st.container():
        st.warning("### 🔑 Gemini API Key Required")
        st.markdown(
            "To analyze ingredient labels with Gemini Multimodal AI, please paste your Gemini API key below. "
            "You can get a free key in 10 seconds from [Google AI Studio](https://aistudio.google.com/app/apikey)."
        )
        col_key, col_btn = st.columns([3, 1])
        with col_key:
            pasted_key = st.text_input(
                "Paste your Gemini API Key here:",
                type="password",
                placeholder="AIzaSy...",
                label_visibility="collapsed",
                key="main_key_input"
            )
        with col_btn:
            if st.button("Connect Key 🚀", type="primary", use_container_width=True):
                if pasted_key and pasted_key.strip():
                    clean_pk = pasted_key.strip()
                    st.session_state.gemini_api_key = clean_pk
                    os.environ["GEMINI_API_KEY"] = clean_pk
                    st.success("✅ API Key connected successfully!")
                    st.rerun()
                else:
                    st.error("Please paste a valid key starting with AIzaSy...")
else:
    st.success("✅ **Gemini 3.6 Flash Connected & Ready!** Take or upload a photo below to analyze ingredients.")


# Input Tabs
tab_camera, tab_upload, tab_samples = st.tabs([
    "📸 Live Camera Capture",
    "📁 Upload Image",
    "🧪 Test Sample Labels"
])

selected_image = None
image_source_label = ""

with tab_camera:
    st.markdown("""
    <div class="camera-control-box">
        <strong>📷 Camera Control:</strong> To conserve battery and prevent unexpected camera activation, click the switch below when you are ready to snap a label.
    </div>
    """, unsafe_allow_html=True)
    
    # Camera toggle to prevent automatic opening
    camera_active = st.toggle("Turn On Camera 📷", value=False, key="camera_toggle_btn")
    
    if camera_active:
        st.markdown("##### Point your camera clearly at the ingredient list:")
        cam_img = st.camera_input("Snap Ingredient Label Photo", key="camera_scanner")
        if cam_img:
            selected_image = cam_img
            image_source_label = "Live Camera Snapshot"
    else:
        st.info("🔒 **Camera is currently OFF.** Switch the toggle above to 'Turn On Camera' whenever you want to snap a photo.")

with tab_upload:
    st.markdown("##### Or upload an image from your device or gallery:")
    uploaded_file = st.file_uploader(
        "Choose an image of an ingredient label",
        type=["jpg", "jpeg", "png", "webp"],
        key="file_uploader"
    )
    if uploaded_file and not selected_image:
        selected_image = uploaded_file
        image_source_label = "Uploaded Image File"

with tab_samples:
    st.markdown("##### Try one of these realistic test label examples (Indian / US / EU standards):")
    
    # Auto-generate samples if missing
    sample_paths = {
        "Baby Oat Soap (EU/US/FSSAI Safe)": "samples/baby_oat_soap.jpg",
        "Processed Snack (FSSAI/FDA Warning)": "samples/processed_snack.jpg",
        "Harsh Chemical Soap (EU/FDA Restricted)": "samples/harsh_chemical_soap.jpg"
    }
    
    if not os.path.exists("samples/baby_oat_soap.jpg"):
        try:
            import generate_samples
            generate_samples.main()
        except Exception:
            pass

    sample_cols = st.columns(3)
    for i, (name, path) in enumerate(sample_paths.items()):
        with sample_cols[i]:
            if os.path.exists(path):
                st.image(path, caption=name, use_container_width=True)
                if st.button(f"Scan {name.split()[0]}", key=f"btn_sample_{i}"):
                    selected_image = Image.open(path)
                    image_source_label = f"Sample: {name}"
            else:
                st.info(f"Sample '{name}' not found.")


# Image Preview & Analysis Action
if selected_image:
    st.markdown("---")
    preview_col, action_col = st.columns([1, 2], gap="medium")
    
    with preview_col:
        st.markdown(f"**Captured Label ({image_source_label}):**")
        st.image(selected_image, use_container_width=True)
            
    with action_col:
        st.markdown("### Ready to Analyze")
        st.markdown(
            f"Click below to send the photo to **{model_option}** acting as an ingredient safety and pediatric toxicology expert evaluated against **{regulatory_standard}**."
        )
        analyze_btn = st.button("🔬 Analyze Ingredients Now", type="primary", use_container_width=True)
        
        if analyze_btn:
            current_key = get_configured_api_key()
            if not current_key:
                st.error("❌ Please provide a valid Gemini API Key above before analyzing.")
            else:
                with st.spinner(f"🔍 Reading ingredients and auditing against {regulatory_standard} with Gemini 3.6 Flash..."):
                    try:
                        full_strictness = f"{strictness_mode} ({regulatory_standard})"
                        report: ProductSafetyReport = analyze_ingredient_image(
                            image_input=selected_image,
                            api_key=current_key,
                            model_name=model_option,
                            strictness=full_strictness,
                        )
                        st.session_state.latest_report = report
                    except Exception as e:
                        st.error(f"❌ Analysis failed: {str(e)}")
                        st.info("Tip: Ensure your API key is valid and the image shows readable text.")


# Render Analysis Results
if "latest_report" in st.session_state and st.session_state.latest_report:
    report: ProductSafetyReport = st.session_state.latest_report
    
    st.markdown("---")
    st.markdown(f"## 📋 Ingredient Safety Audit: {report.product_name or 'Scanned Product'}")
    
    # Top Metrics Row
    m_col1, m_col2, m_col3 = st.columns(3)
    
    with m_col1:
        verdict_class = "verdict-healthy" if report.overall_verdict == "HEALTHY_SAFE" else ("verdict-caution" if report.overall_verdict == "MODERATE_CAUTION" else "verdict-warning")
        verdict_icon = "🟢" if report.overall_verdict == "HEALTHY_SAFE" else ("🟡" if report.overall_verdict == "MODERATE_CAUTION" else "🔴")
        verdict_text = report.overall_verdict.replace("_", " ")
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Overall Safety Rating</div>
            <div class="metric-num" style="font-size: 1.4rem; margin-top: 6px;">{verdict_icon} {verdict_text}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with m_col2:
        child_icon = "👶✅" if report.child_safe == "YES_SAFE" else ("👶⚠️" if report.child_safe == "CAUTION_ADVISED" else "👶🚫")
        child_text = report.child_safe.replace("_", " ")
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Child Safety Status</div>
            <div class="metric-num" style="font-size: 1.4rem; margin-top: 6px;">{child_icon} {child_text}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with m_col3:
        score_color = "#16A34A" if report.safety_score >= 7 else ("#D97706" if report.safety_score >= 4 else "#DC2626")
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Clean Index Score</div>
            <div class="metric-num" style="color: {score_color};">{report.safety_score} / 10</div>
        </div>
        """, unsafe_allow_html=True)
        
    # Verdict Headline Banner
    st.markdown(f"""
    <div class="verdict-card {verdict_class}" style="margin-top: 20px;">
        <h4 style="margin: 0 0 6px 0;">{verdict_icon} {report.verdict_headline}</h4>
        <div style="font-size: 0.95rem; opacity: 0.9;">Category: <strong>{report.product_category}</strong> | Evaluated Standard: <strong>{regulatory_standard}</strong></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Child-Safe Detailed Callout Box
    child_box_class = "child-yes" if report.child_safe == "YES_SAFE" else ("child-caution" if report.child_safe == "CAUTION_ADVISED" else "child-no")
    child_title = "👶 Child-Safe Verified" if report.child_safe == "YES_SAFE" else ("⚠️ Caution for Children & Sensitive Skin" if report.child_safe == "CAUTION_ADVISED" else "🚫 Not Recommended for Children")
    
    st.markdown(f"""
    <div class="child-safe-box {child_box_class}">
        <h5 style="margin: 0 0 6px 0;">{child_title}</h5>
        <div style="font-size: 0.95rem; line-height: 1.5;">{report.child_safe_explanation}</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Bullet Points: Why this verdict was given
    st.markdown("### 🔍 Why This Verdict Was Assigned")
    for reason in report.key_reasons:
        st.markdown(f"""
        <div class="reason-item">
            <span>📌</span>
            <div>{reason}</div>
        </div>
        """, unsafe_allow_html=True)
        
    # Flagged Ingredients vs Beneficial Actives
    tag_col1, tag_col2 = st.columns(2, gap="medium")
    
    with tag_col1:
        st.markdown("##### ⚠️ Flagged Ingredients of Concern")
        if report.flagged_ingredients:
            pills = "".join([f'<span class="badge-pill badge-avoid">{item}</span>' for item in report.flagged_ingredients])
            st.markdown(pills, unsafe_allow_html=True)
        else:
            st.markdown("*(No high-risk toxic chemicals flagged)*")
            
        if report.potential_allergens:
            st.markdown("<div style='margin-top: 12px;'><strong>Allergens & Sensitizers:</strong></div>", unsafe_allow_html=True)
            allergen_pills = "".join([f'<span class="badge-pill badge-allergen">{item}</span>' for item in report.potential_allergens])
            st.markdown(allergen_pills, unsafe_allow_html=True)

    with tag_col2:
        st.markdown("##### 🌿 Wholesome & Beneficial Ingredients")
        if report.beneficial_ingredients:
            ben_pills = "".join([f'<span class="badge-pill badge-safe">{item}</span>' for item in report.beneficial_ingredients])
            st.markdown(ben_pills, unsafe_allow_html=True)
        else:
            st.markdown("*(No significant beneficial or active botanical ingredients detected)*")

    # Detailed Ingredient Breakdown Table
    if report.ingredient_breakdown:
        st.markdown("---")
        st.markdown("### 🧪 Full Ingredient Breakdown & Purpose")
        
        table_data = []
        for ing in report.ingredient_breakdown:
            status_icon = "🟢 Safe" if ing.safety_level == "Safe" else ("🟡 Caution" if ing.safety_level == "Caution" else "🔴 Avoid")
            table_data.append({
                "Ingredient": ing.name,
                "Function / Purpose": ing.purpose_or_function,
                "Safety Level": status_icon,
                "Toxicology Notes & Health Implications": ing.details,
            })
            
        st.dataframe(
            table_data,
            use_container_width=True,
            hide_index=True
        )

    # Expert Recommendations & Alternatives
    st.markdown("---")
    rec_col1, rec_col2 = st.columns(2)
    
    with rec_col1:
        st.info(f"**💡 Expert Recommendation:**\n\n{report.recommendation_summary}")
        
    with rec_col2:
        if report.safer_alternatives_tip:
            st.success(f"**🌿 Healthier Alternatives Tip:**\n\n{report.safer_alternatives_tip}")
        else:
            st.success("**🌿 Healthier Alternatives Tip:**\n\nLook for FSSAI Jaivik Bharat (Organic India), USDA Organic, or EWG Verified certifications with whole-food ingredients.")

    # Export Report Options
    with st.expander("📥 Export / Download Safety Report"):
        json_str = report.model_dump_json(indent=2)
        st.download_button(
            label="Download JSON Report",
            data=json_str,
            file_name="ingredient_safety_report.json",
            mime="application/json"
        )
        
        md_export = f"""# Ingredient Safety Report: {report.product_name or 'Product'}
- **Category:** {report.product_category}
- **Standard:** {regulatory_standard}
- **Overall Verdict:** {report.overall_verdict}
- **Score:** {report.safety_score}/10
- **Child Safe:** {report.child_safe}

## Child Safety Rationale
{report.child_safe_explanation}

## Key Reasons
""" + "\n".join([f"- {r}" for r in report.key_reasons]) + f"""

## Recommendations
{report.recommendation_summary}
"""
        st.download_button(
            label="Download Markdown Report",
            data=md_export,
            file_name="ingredient_safety_report.md",
            mime="text/markdown"
        )
