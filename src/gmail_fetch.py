import base64
import datetime
from pathlib import Path
from io import BytesIO
import pandas as pd
from googleapiclient.discovery import build

from gmail_auth import authenticate_gmail

TMP_DIR = Path("/tmp")


def find_attachments_recursively(parts):
    attachments = []
    for part in parts:
        filename = part.get("filename", "")
        if filename.lower().endswith(".xlsx") and "attachmentId" in part.get("body", {}):
            attachments.append({"filename": filename, "attachmentId": part["body"]["attachmentId"]})
        elif part.get("parts"):
            attachments.extend(find_attachments_recursively(part["parts"]))
    return attachments


def clean_and_convert_to_csv(excel_bytes, original_filename):
    try:
        df = pd.read_excel(BytesIO(excel_bytes), engine="openpyxl")
        df.columns.values[0] = 'merchant_sku'
        df.columns.values[1] = 'price'
        df['price'] = pd.to_numeric(df['price'], errors='coerce')

        if 'Vekt pr stykk' in df.columns and 'Mengdeintervall' in df.columns:
            for idx, row in df.iterrows():
                base = row['price']
                weight = row.get('Vekt pr stykk')
                amount = row.get('Mengdeintervall')
                if pd.notna(weight):
                    df.at[idx, 'price'] = round(base * weight, 2)
                elif pd.notna(amount):
                    df.at[idx, 'price'] = round(base * amount, 2)

        df.drop_duplicates(subset=["merchant_sku"], inplace=True)

        cleaned_name = Path(original_filename).stem + "_cleaned.csv"
        cleaned_path = TMP_DIR / cleaned_name
        df[["merchant_sku", "price"]].to_csv(cleaned_path, index=False)

        print(f"✅ Cleaned and saved: {cleaned_path}")
        return cleaned_path

    except Exception as e:
        print(f"❌ Failed to clean {original_filename}: {e}")
        return None


def fetch_and_clean_from_gmail():
    service = authenticate_gmail()
    from_date = "2025/07/07"
    to_date = datetime.date.today().strftime("%Y/%m/%d")
    query = f'subject:"Wolt kalkyledato" has:attachment after:{from_date} before:{to_date}'

    print(f"🔍 Gmail query: {query}")
    results = service.users().messages().list(userId='me', q=query).execute()
    messages = results.get('messages', [])
    cleaned_files = []
    today_str = datetime.date.today().strftime("%d.%m.%y")

    for msg in messages:
        msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
        parts = msg_data.get('payload', {}).get('parts', [])
        attachments = find_attachments_recursively(parts)

        for attachment_info in attachments:
            filename = attachment_info['filename']
            if today_str not in filename:
                continue
            cleaned_path = TMP_DIR / (Path(filename).stem + "_cleaned.csv")
            attachment = service.users().messages().attachments().get(
                userId='me', messageId=msg['id'], id=attachment_info['attachmentId']
            ).execute()
            file_data = base64.urlsafe_b64decode(attachment['data'])
            cleaned_csv = clean_and_convert_to_csv(file_data, filename)
            if cleaned_csv:
                cleaned_files.append(cleaned_csv)

    print(f"📥 Total files prepared: {len(cleaned_files)}")
    return cleaned_files
