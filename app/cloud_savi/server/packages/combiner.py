from datetime import datetime, timedelta
from downloader import download
from uploader import upload
from details_extracter import extract_details
from json_db_man import load_json, save_json, make_json_files

import requests
import os

# ================= CONFIG =================

DOMAIN = "127.0.0.1:8000"
DIR = "data/cloud_savi"

UPLOADS = f"{DIR}/uploads_data.json"
DOWNLOADS = f"{DIR}/downloads_data.json"
DELETED = f"{DIR}/deleted.json"

os.makedirs(DIR, exist_ok=True)

# ensure json files exist
make_json_files([UPLOADS, DOWNLOADS, DELETED])


# ================= HELPERS =================

def now():
    """Return current UTC timestamp string."""
    return datetime.utcnow().isoformat()


def after_24_hours():
    """Return timestamp after 24 hours."""
    return (datetime.utcnow() + timedelta(hours=24)).isoformat()


def html_get(link: str) -> str:
    """Fetch HTML safely."""
    response = requests.get(link, timeout=20)
    response.raise_for_status()
    return response.text


# ================= UPLOADER =================

def uploader(path: str):
    """
    Upload file → extract details → store metadata.
    """
    email = "random2010@gmail.com"

    # Upload file
    link = upload(path, email)

    # Extract page details
    html = html_get(link)
    details = extract_details(html)

    file_id = details.get("File ID(s)")
    name = details.get("File Name")
    exp_date_server = details.get("Expiration Date")

    if not file_id:
        raise ValueError("File ID not found in extracted details")

    # Load DB
    uploads_data = load_json(UPLOADS)

    our_link = f"http://{DOMAIN}/cloud-savi/download-file/{file_id}"

    data_to_save = {
        "ID": file_id,
        "FILE": name,
        "EXP_DATE_FOR_SENDKARO": exp_date_server,
        "IS_USR_PRO": False,
        "OUR_DEL_DATE": after_24_hours(),
        "SEND_KARO_URL": link,
        "OUR_SERVER_URL": our_link,
        "UPLOADED_AT": now()
    }

    uploads_data.append(data_to_save)
    save_json(UPLOADS, uploads_data)

    return data_to_save


# ================= DOWNLOADER =================

def downloader(link: str, file_id: str,
               exp_date_server: str,
               our_link: str):
    """
    Register download + schedule deletion record.
    """

    downloads_data = load_json(DOWNLOADS)
    deleted_data = load_json(DELETED)

    # ---- log download ----
    download_record = {
        "ID": file_id,
        "TIME": now()
    }
    downloads_data.append(download_record)

    # ---- deletion schedule ----
    delete_record = {
        "ID": file_id,
        "EXP_DATE_FOR_SENDKARO": exp_date_server,
        "OUR_DELETED_DATE": after_24_hours(),
        "SENDKARO_URL": link,
        "OUR_SERVER_URL": our_link
    }
    deleted_data.append(delete_record)

    # Save databases
    save_json(DOWNLOADS, downloads_data)
    save_json(DELETED, deleted_data)

    # Optional: trigger actual download
    download(link)

    return {
        "download_logged": True,
        "delete_scheduled": True
    }
