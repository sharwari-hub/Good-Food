import os
from PIL import Image, ImageDraw


def create_label_image(filename: str, title: str, subtitle: str, standard_badge: str, ingredients_text: str, bg_color="#F8FAFC", border_color="#CBD5E1"):
    os.makedirs("samples", exist_ok=True)
    width, height = 740, 480
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Outer border
    draw.rectangle([10, 10, width - 10, height - 10], outline=border_color, width=3)
    draw.rectangle([18, 18, width - 18, height - 18], outline="#94A3B8", width=1)

    # Header banner
    draw.rectangle([18, 18, width - 18, 85], fill="#0F172A")
    draw.text((32, 28), title.upper(), fill="#FFFFFF")
    draw.text((32, 52), subtitle, fill="#94A3B8")

    # Standard badge
    draw.rectangle([width - 240, 28, width - 30, 58], fill="#1E293B", outline="#475569", width=1)
    draw.text((width - 230, 36), standard_badge, fill="#38BDF8")

    # Section header
    draw.text((32, 105), "INGREDIENTS / INGRÉDIENTS (COMPOSITION):", fill="#0F172A")
    
    # Wrap and draw ingredients text
    words = ingredients_text.split()
    lines = []
    current_line = []
    max_chars_per_line = 58
    current_len = 0
    for word in words:
        if current_len + len(word) + 1 > max_chars_per_line:
            lines.append(" ".join(current_line))
            current_line = [word]
            current_len = len(word)
        else:
            current_line.append(word)
            current_len += len(word) + 1
    if current_line:
        lines.append(" ".join(current_line))

    y = 138
    for line in lines:
        draw.text((32, y), line, fill="#334155")
        y += 24

    # Footer standard declaration simulation
    draw.rectangle([32, height - 65, width - 32, height - 63], fill="#CBD5E1")
    draw.text((32, height - 50), "COMPLIANCE: FSSAI / US FDA / EU EC 1223/2009 AUDIT BENCHMARK | EXP: 12/2028", fill="#64748B")

    path = os.path.join("samples", filename)
    img.save(path, quality=95)
    print(f"Generated sample label: {path}")


def main():
    # 1. Clean Baby Oat Soap (EU / Indian / US Pediatric Compliant)
    create_label_image(
        filename="baby_oat_soap.jpg",
        title="PureCare Baby Ultra-Gentle Wash",
        subtitle="Dermatologist Tested - Tear Free Formula",
        standard_badge="EU / US / FSSAI SAFE",
        ingredients_text=(
            "Aqua (Purified Water), Colloidal Oatmeal (Avena Sativa), Organic Aloe Barbadensis Leaf Juice, "
            "Vegetable Glycerin, Coco-Glucoside, Sodium Cocoyl Glycinate, Calendula Officinalis Flower Extract, "
            "Chamomilla Recutita (Chamomile) Extract, Hydrolyzed Jojoba Esters, Xanthan Gum, Citric Acid, Potassium Sorbate."
        ),
        bg_color="#F0FDF4",
        border_color="#86EFAC"
    )

    # 2. Ultra-Processed Packaged Food (FSSAI INS & US FDA Common Additives)
    create_label_image(
        filename="processed_snack.jpg",
        title="MegaCrunch Masala Cheese Puffs",
        subtitle="Ultra-Processed Extruded Corn Snack",
        standard_badge="FSSAI INS / FDA WARNING",
        ingredients_text=(
            "Degerminated Corn Meal, Refined Palm Olein, High Fructose Corn Syrup, "
            "Maltodextrin, Monosodium Glutamate (INS 621 / Flavor Enhancer), Salt, Artificial Flavor, "
            "Tartrazine / Yellow 5 (INS 102), Sunset Yellow (INS 110), Allura Red (INS 129), "
            "Antioxidant TBHQ (INS 319), Preservative Sodium Benzoate (INS 211)."
        ),
        bg_color="#FFFBEB",
        border_color="#FCD34D"
    )

    # 3. Harsh Antibacterial Bar (EU & US FDA Restricted Chemical Additives)
    create_label_image(
        filename="harsh_chemical_soap.jpg",
        title="DeepClean Total Antibacterial Bar",
        subtitle="Maximum Strength Deodorant Soap",
        standard_badge="EU / FDA RESTRICTED",
        ingredients_text=(
            "Sodium Palmate, Sodium Lauryl Sulfate (SLS), Triclosan 0.3% (Antibacterial Agent), "
            "Synthetic Parfum / Fragrance, PEG-40 Hydrogenated Castor Oil, Propylparaben, Methylparaben, "
            "Tetrasodium EDTA, BHT, Titanium Dioxide (CI 77891), D&C Red No. 33, FD&C Blue No. 1."
        ),
        bg_color="#FEF2F2",
        border_color="#FCA5A5"
    )


if __name__ == "__main__":
    main()
