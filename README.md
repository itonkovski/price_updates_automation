# 🧾 Wolt Price Update Automation

This Cloud Function automates daily price updates for Wolt venues by:

- 📥 Fetching Excel attachments from Gmail.
- 🧼 Cleaning and converting them to CSV.
- 💰 Parsing prices and formatting them for Wolt API.
- 🚀 Sending PATCH requests to update venue item prices.

---

## 📁 Project Structure

```
price_update_tests/
├── src/
│   ├── main.py                  # Entry point for Cloud Function
│   ├── gmail_auth.py            # Gmail authentication + token refresh (via GCS)
│   ├── gmail_fetch.py           # Fetch & clean Excel files from Gmail
│   ├── price_loader.py          # Load and validate price items from CSVs
│   ├── config_loader.py         # Load venue credentials from JSON
│   ├── venue_updater.py         # Send price update PATCH requests to Wolt
│
├── config/
│   └── venues.json              # Per-venue credentials and settings
│
├── requirements.txt             # Python package dependencies
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

---

## ⚙️ Requirements

- Python 3.12
- Google Cloud Project with:
  - Cloud Functions
  - Cloud Storage
  - Gmail API enabled
- A Gmail account with forwarded price emails

---

## ☁️ Gmail Token Handling

This function authenticates using a Gmail `token.json` that is:

- Initially created locally via OAuth2 flow.
- Uploaded and refreshed from **Google Cloud Storage** (`price-update-csvs/oauth_tokens/token.json`).

No local file storage is used in production.

---

## 🔄 Daily Workflow

1. Function is triggered (manually or via scheduler).
2. Gmail is searched for matching emails with subject:  
   `Wolt kalkyledato`
3. Attachments are downloaded, cleaned, and parsed.
4. Final data is converted to:
   ```json
   {"sku": "123456", "price": 1990}
   ```
5. Wolt API is called for each venue in `config/venues.json`.

---

## 📦 Deployment

To deploy on Google Cloud (if needed later):

```bash
gcloud functions deploy priceUpdateDaily \
  --runtime python312 \
  --trigger-http \
  --entry-point main \
  --source src \
  --allow-unauthenticated \
  --region=europe-west1 \
  --project=price-updates-automation \
  --timeout=540s
```

---

## 📧 Gmail OAuth Setup (one-time)

Use this once locally to generate the initial `token.json`:

```python
from google_auth_oauthlib.flow import InstalledAppFlow

flow = InstalledAppFlow.from_client_secrets_file(
    'credentials.json',
    scopes=['https://www.googleapis.com/auth/gmail.readonly']
)
creds = flow.run_local_server(port=0)

with open('token.json', 'w') as token:
    token.write(creds.to_json())
```

Then upload it to your bucket:

```bash
gsutil cp token.json gs://price-update-csvs/oauth_tokens/token.json
```

---

## 👤 Author

Maintained by Ivo Tonkovski  
For questions, open an issue or contact `itonkovski@gmail.com`.