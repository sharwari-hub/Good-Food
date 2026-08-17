import os
from PIL import Image, ImageDraw, ImageFont


def create_label_image(filename: str, title: str, subtitle: str, ingredients_text: str, bg_color="#F8FAFC", border_color="#CBD5E1"):
    os.makedirs("samples", exist_ok=True)
    width, height = 700, 450
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)

    # Outer border
    draw.rectangle([10, 10, width - 10, height - 10], outline=border_color, width=3)
    draw.rectangle([20, 20, width - 20, height - 20], outline="#94A3B8", width=1)

    # Header
    draw.rectangle([20, 20, width - 20, 80], fill="#1E293B")
    
    # Simple fallback bitmap fonts / default draw text
    # Draw title
    draw.text((35, 30), title.upper(), fill="#FFFFFF")
    draw.text((35, 55), subtitle, fill="#94A3B8")

    # Section header
    draw.text((35, 100), "INGREDIENTS / INGRÉDIENTS:", fill="#0F172A")
    
    # Wrap and draw ingredients text
    words = ingredients_text.split()
    lines = []
    current_line = []
    
    # Approximate char wrap
    max_chars_per_line = 55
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

    y = 135
    for line in lines:
        draw.text((35, y), line, fill="#334155")
        y += 24

    # Footer barcode simulation
    draw.rectangle([35, height - 60, width - 35, height - 58], fill="#CBD5E1")
    draw.text((35, height - 45), "PRODUCT OF USA | EXP: 12/2028 | LOT: #849204A", fill="#64748B")

    path = os.path.join("samples", filename)
    img.save(path, quality=95)
    print(f"Generated sample label: {path}")


def main():
    # 1. Clean Baby Soap
    create_label_image(
        filename="baby_oat_soap.jpg",
        title="PureCare Baby Ultra-Gentle Wash",
        subtitle="Dermatologist Tested - Tear Free Formula",
        ingredients_text=(
            "Aqua (Purified Water), Colloidal Oatmeal (Avena Sativa), Organic Aloe Barbadensis Leaf Juice, "
            "Vegetable Glycerin, Coco-Glucoside, Sodium Cocoyl Glycinate, Calendula Officinalis Flower Extract, "
            "Chamommilla Recutita (Chamomile) Extract, Hydrolyzed Jojoba Esters, Xanthan Gum, Citric Acid, Potassium Sorbate."
        ),
        bg_color="#F0FDF4",
        border_color="#86EFAC"
    )

    # 2. Ultra-Processed Warning Food
    create_label_image(
        filename="processed_snack.jpg",
        title="MegaCrunch Neon Cheese Puffs",
        subtitle="Artificially Flavored Corn Snack",
        ingredients_text=(
            "Degerminated Yellow Corn Meal, Partially Hydrogenated Soybean and Palm Oil, High Fructose Corn Syrup, "
            "Maltodextrin, Monosodium Glutamate (MSG), Whey Powder, Salt, Artificial Flavor, Sodium Benzoate (Preservative), "
            "Red 40 Lake, Yellow 5 Lake, Yellow 6, BHT and TBHQ (to preserve freshness), Disodium Inosinate."
        ),
        bg_color="#FFFBEB",
        border_color="#FCD34D"
    )

    # 3. Harsh Antibacterial Bar Soap
    create_label_image(
        filename="harsh_chemical_soap.jpg",
        title="DeepClean Total Antibacterial Bar",
        subtitle="Maximum Strength Deodorant Soap",
        ingredients_text=(
            "Sodium Palmate, Sodium Lauryl Sulfate (SLS), Triclosan 0.3%, Synthetic Parfum / Fragrance, "
            "PEG-40 Hydrogenated Castor Oil, Propylparaben, Methylparaben, Tetrasodium EDTA, BHT, "
            "Titanium Dioxide (CI 77891), D&C Red No. 33, FD&C Blue No. 1."
        ),
        bg_color="#FEF2F2",
        border_color="#FCA5A5"
    )


if __name__ == "__main__":
    main()
