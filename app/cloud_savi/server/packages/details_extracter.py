import re
from bs4 import BeautifulSoup
from typing import Dict, Any


def extract_details(html: str) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    d = {
        "File Name": "Not found",
        "Expiration Date": "Not found",
        "CSRF Token": "Not found",
        "Transfer ID": "Not found",
        "File ID(s)": [],
    }

    # File name
    title = soup.select_one("p.file-title, h1, .file-name, [class*=title]")
    if title:
        d["File Name"] = title.get_text(strip=True)

    # Expiration
    exp = soup.select_one("p.mb-0, .expires, [class*=expire]")
    if exp:
        txt = exp.get_text(separator=" ", strip=True)
        d["Expiration Date"] = txt.replace("Expires on", "").strip()

    # CSRF
    csrf_tag = soup.find("meta", {"name": "csrf-token"})
    if csrf_tag and csrf_tag.get("content"):
        d["CSRF Token"] = csrf_tag["content"]

    # Transfer ID (most reliable from JS)
    for script in soup.find_all("script"):
        if script.string and any(k in script.string.lower() for k in ["transferid", "transferidentifier"]):
            m = re.search(r'(?:transferIdentifier|transfer_id)\s*[:=]\s*["\']([^"\']+)["\']', script.string, re.I)
            if m:
                d["Transfer ID"] = m.group(1)
                break

    # File IDs from buttons
    d["File ID(s)"] = [
        btn.get("data-id") or btn.get("data-file-id")
        for btn in soup.select("[data-id], [data-file-id], .download-btn")
        if btn.get("data-id") or btn.get("data-file-id")
    ]

    return d