import requests

def update_venue(venue, items):
    """📡 Send price updates to Wolt for a single venue."""
    url = f"https://pos-integration-service.wolt.com/venues/{venue['id']}/items"
    payload = {"data": items}

    print(f"📡 Updating {venue['name']} ({venue['id']}) with {len(items)} items...")

    for i, item in enumerate(items, 1):
        print(f"   🔢 {i}. SKU: {item['sku']} → {item['price']} cents")

    try:
        response = requests.patch(
            url,
            auth=(venue["username"], venue["password"]),
            headers={"Content-Type": "application/json"},
            json=payload
        )

        if response.status_code == 202:
            print(f"✅ Successfully updated {len(items)} items at {venue['name']}")
            print(f"🧾 Response body: {response.text}")
        elif response.status_code == 429:
            print(f"🔁 Rate limited (429) by Wolt for {venue['name']}")
        else:
            print(f"❌ Failed update for {venue['name']}: {response.status_code} — {response.text}")
    except Exception as e:
        print(f"🚨 Network error with {venue['name']}: {e}")
