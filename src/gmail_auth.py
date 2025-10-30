import json
from google.cloud import storage
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GoogleRequest
from googleapiclient.discovery import build

# --- Constants ---
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
BUCKET_NAME = "price-update-csvs"
TOKEN_BLOB_PATH = "oauth_tokens/token.json"

def load_token_from_gcs():
    """🔐 Load Gmail token from GCS."""
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(TOKEN_BLOB_PATH)

    if not blob.exists():
        raise FileNotFoundError(f"❌ Token not found in GCS: gs://{BUCKET_NAME}/{TOKEN_BLOB_PATH}")

    token_data = blob.download_as_bytes()
    creds = Credentials.from_authorized_user_info(json.loads(token_data), SCOPES)
    print("✅ Loaded Gmail token from GCS")
    return creds

def save_token_to_gcs(creds):
    """💾 Save refreshed Gmail token back to GCS."""
    client = storage.Client()
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(TOKEN_BLOB_PATH)
    blob.upload_from_string(creds.to_json(), content_type='application/json')
    print("💾 Token refreshed and saved back to GCS")

def authenticate_gmail():
    """🔑 Authenticate Gmail with token auto-refresh if needed."""
    creds = load_token_from_gcs()

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("♻️ Gmail token expired, refreshing...")
            creds.refresh(GoogleRequest())
            save_token_to_gcs(creds)
        else:
            raise Exception("🚫 No valid Gmail credentials and no refresh token available")
    else:
        print("🟢 Gmail token is still valid — no refresh needed")

    return build('gmail', 'v1', credentials=creds)
