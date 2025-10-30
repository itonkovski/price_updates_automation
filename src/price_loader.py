import csv

def load_all_price_updates(csv_files):
    """🧾 Load and validate price updates from CSVs."""
    all_items = {}

    for csv_path in csv_files:
        print(f"📄 Reading: {csv_path.name}")
        with open(csv_path, newline='') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, 1):
                try:
                    sku = row["merchant_sku"].strip()
                    price_eur = float(row["price"])
                    price_cents = int(round(price_eur * 100))
                    all_items[sku] = price_cents
                    print(f"✅ Will update: {sku} → {price_cents} cents")
                except Exception as e:
                    print(f"⚠️ Skipping row #{i} in {csv_path.name}: {row} — Reason: {e}")
    
    item_list = [{"sku": sku, "price": price} for sku, price in all_items.items()]
    print(f"🧾 Total valid items prepared: {len(item_list)}")
    return item_list
