[README.md](https://github.com/user-attachments/files/31150616/README.md)
# 🥗 Good Food: AI Ingredient Safety Expert
*Created for **AGENT S***

A Streamlit web application powered by the official Google GenAI SDK (`google-genai`) and Gemini Multimodal Flash.

Snap a photo of any food, beverage, soap, or cosmetic ingredient label directly from your camera, and receive a comprehensive toxicology breakdown, child-safe evaluation, and clear health verdict.

---

## ✨ Features

- 📸 **Live Camera Capture**: Real-time snapshot taking via `st.camera_input`.
- 📁 **File Upload & Demo Presets**: Upload your own photos or try pre-built realistic food/soap label samples.
- 🤖 **Gemini Multimodal Flash AI**: Uses the official `google-genai` SDK with strict Pydantic structured output validation.
- 🟢/🔴 **Health & Safety Verdict**: Clear status banner with clean index score (1-10).
- 👶 **Child-Safe Assessment**: Specialized pediatric toxicology audit evaluating infant skin barrier, chemical exposure, artificial dyes, and allergens.
- 📌 **Why This Verdict**: Clear bullet points highlighting the reasons for the evaluation.
- 🧪 **Full Ingredient Table**: Complete breakdown of each ingredient, its function, safety level (Safe / Caution / Avoid), and toxicological notes.
- 📥 **Export Reports**: Download audits in Markdown or JSON format.

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+ installed
- A Google Gemini API Key (obtain from [Google AI Studio](https://aistudio.google.com/))

### 2. Setup Virtual Environment & Dependencies

```bash
cd C:\Users\SHREYANK\.gemini\antigravity\scratch\ingredient_safety_scanner

# Activate the venv
.\.venv\Scripts\Activate.ps1

# Install requirements (if not already installed)
pip install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

### 3. Generate Sample Labels (Optional)

```bash
python generate_samples.py
```

### 4. Run the Streamlit Application

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`. Enter your Gemini API key in the sidebar, snap an ingredient label with your camera, and click **Analyze Ingredients Now**!
