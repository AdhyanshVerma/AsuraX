import requests
import re
import uuid
import math
import os
from bs4 import BeautifulSoup

def upload(file_path: str, sender_email: str = "randwa@google.com") -> str:
    """Upload file to sendkaro.com and return shareable download link."""
    base = "https://sendkaro.com"
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130.0.0.0",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Origin": base,
    })

    # 1. Get fresh page + CSRF
    try:
        r = s.get(f"{base}/en", timeout=12)
        r.raise_for_status()
    except Exception as e:
        raise RuntimeError(f"Cannot reach SendKaro homepage: {e}")

    soup = BeautifulSoup(r.text, "html.parser")
    csrf_tag = soup.find("meta", attrs={"name": "csrf-token"})
    csrf = csrf_tag["content"] if csrf_tag else None

    if not csrf:
        # Fallback: look in scripts or input
        for script in soup.find_all("script"):
            if script.string and "csrf_token" in script.string.lower():
                m = re.search(r'csrf_token["\']\s*:\s*["\']([^"\']+)', script.string, re.I)
                if m:
                    csrf = m.group(1)
                    break
    if not csrf:
        raise RuntimeError("CSRF token not found in 2026 page structure")

    headers = {"X-CSRF-TOKEN": csrf}

    # 2. Modern upload flow (many services simplified in 2025+)
    # Try single POST first (preferred if small file), fallback to chunked
    size = os.path.getsize(file_path)
    fname = os.path.basename(file_path)

    # ── Attempt simple multipart upload ──
    try:
        with open(file_path, "rb") as f:
            files = {"file": (fname, f, "application/octet-stream")}
            data = {"sender_email": sender_email}
            r = s.post(f"{base}/en/upload", headers=headers, files=files, data=data, timeout=60)
            r.raise_for_status()
            js = r.json()
            if js.get("success") or js.get("id"):
                file_id = js.get("id") or js.get("file_id")
            elif "transfer_download_link" in js:
                return js["transfer_download_link"]
            else:
                file_id = None
    except:
        file_id = None

    if file_id:
        # Create link
        payload = {"sender_email": sender_email, "files[]": file_id}
        r = s.post(f"{base}/en/transfer/createlink", headers=headers, data=payload, timeout=15)
        r.raise_for_status()
        js = r.json()
        if js.get("transfer_download_link"):
            return js["transfer_download_link"]
        raise RuntimeError(f"Link creation failed: {js}")

    # ── Fallback: old chunked style (still works on some transfers) ──
    chunk_size = 10 * 1024 * 1024
    total_chunks = math.ceil(size / chunk_size)
    dzuuid = str(uuid.uuid4())

    for i in range(total_chunks):
        offset = i * chunk_size
        with open(file_path, "rb") as f:
            f.seek(offset)
            chunk = f.read(min(chunk_size, size - offset))

        files = {"file": (fname, chunk, "application/octet-stream")}
        data = {
            "dzuuid": dzuuid,
            "dzchunkindex": str(i),
            "dztotalfilesize": str(size),
            "dzchunksize": str(chunk_size),
            "dztotalchunkcount": str(total_chunks),
            "dzchunkbyteoffset": str(offset),
        }

        r = s.post(f"{base}/en/upload", headers=headers, files=files, data=data, timeout=40)
        r.raise_for_status()

        if i == total_chunks - 1:
            js = r.json()
            if js.get("type") != "success":
                raise RuntimeError(f"Chunked upload failed: {js.get('msg', js)}")
            file_id = js.get("id")

    if not file_id:
        raise RuntimeError("No file ID received after upload")

    # Create share link
    payload = {"sender_email": sender_email, "files[]": file_id}
    r = s.post(f"{base}/en/transfer/createlink", headers=headers, data=payload, timeout=15)
    r.raise_for_status()
    js = r.json()

    link = js.get("transfer_download_link")
    if not link:
        raise RuntimeError(f"No download link in response: {js}")

    return link