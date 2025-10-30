from flask import jsonify, Request
from gmail_fetch import fetch_and_clean_from_gmail
from price_loader import load_all_price_updates
from config_loader import load_venues_config
from venue_updater import update_venue
import datetime
import time


def run_update_process():
    print("⚙️ Starting update process...")
    try:
        venues = load_venues_config()
    except Exception as e:
        print("❌ Failed to load config:", e)
        return

    try:
        relevant_files = fetch_and_clean_from_gmail()
        if not relevant_files:
            print("⚠️ No relevant CSVs found.")
            return

        items = load_all_price_updates(relevant_files)
        if not items:
            print("⚠️ No valid items found.")
            return

        print(f"🏪 Loaded {len(venues)} venues from config.")
        for venue in venues:
            venue_name = venue.get("name", "Unnamed Venue")
            venue_id = venue.get("id")
            if not venue_id or not venue.get("username") or not venue.get("password"):
                print(f"⚠️ Skipping venue '{venue_name}' — missing credentials.")
                continue
            print(f"➡️ Processing venue: {venue_name} ({venue_id})")
            update_venue(venue, items)
            time.sleep(1)

        print(f"🌟 Update process completed for {len(venues)} venue(s).")
    except Exception as e:
        print("❌ Unexpected error in run_update_process():", e)
        import traceback
        print(traceback.format_exc())


def main(request: Request):
    print("🚀 Function triggered at", datetime.datetime.utcnow().isoformat())
    try:
        run_update_process()
        return jsonify({"status": "success"}), 200
    except Exception as e:
        import traceback
        print("🔥 Unhandled error in main():", e)
        print(traceback.format_exc())
        return jsonify({"status": "error", "message": str(e)}), 500
