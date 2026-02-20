import requests
import re
import os
from typing import Union, Dict, Tuple, Any, Optional
from pathlib import Path

from .details_extracter import extract_details


def download(
    url_or_details: Union[str, Dict[str, Any]],
    output_dir: str = ".",
    prefer_single: bool = False,           # ← default False = more reliable
    file_id_index: int = 0,
    custom_filename: Optional[str] = None,
    timeout: float = 45.0,
) -> Union[Tuple[str, str], str]:
    """
    Download from sendkaro.com - prefers /all/ (zip) in 2026
    Returns (path, filename) or error str
    """
    output_dir = str(Path(output_dir).resolve())
    os.makedirs(output_dir, exist_ok=True)

    if isinstance(url_or_details, str):
        try:
            r = requests.get(url_or_details, timeout=12)
            r.raise_for_status()
            details = extract_details(r.text)
        except Exception as e:
            return f"Page fetch failed: {type(e).__name__} {e}"
    else:
        details = url_or_details

    transfer_id = details.get("Transfer ID")
    csrf = details.get("CSRF Token")

    if transfer_id in ("Not found", None) or not csrf or csrf == "Not found":
        return "Missing Transfer ID or CSRF – site structure likely changed"

    base = "https://sendkaro.com"
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130.0.0.0",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": f"{base}/en/d/{transfer_id}",
        "Origin": base,
    })

    try:
        # Prefer /all/ → usually zip even for single file
        endpoint = f"{base}/en/d/{transfer_id}/all/request"
        params = {"_token": csrf}           # many need _token in query now
        r = s.get(endpoint, params=params, headers={"X-CSRF-TOKEN": csrf}, timeout=timeout)

        if r.status_code >= 400:
            # Fallback try single if explicitly wanted
            if prefer_single and details.get("File ID(s)"):
                fid = details["File ID(s)"][file_id_index]
                endpoint = f"{base}/en/d/{transfer_id}/single/request"
                r = s.post(endpoint, data={"id": fid}, headers={"X-CSRF-TOKEN": csrf}, timeout=timeout)

        r.raise_for_status()
        js = r.json()

        if js.get("error"):
            return f"API error: {js['error']}"

        dl_url = js.get("download_link") or js.get("url") or js.get("link")
        if not dl_url:
            return "No download URL in JSON response"

        # Download
        with s.get(dl_url, stream=True, timeout=90) as resp:
            resp.raise_for_status()

            cd = resp.headers.get("Content-Disposition", "")
            m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";\r\n]+)', cd, re.I)
            fname = (m.group(1).strip() if m
                     else custom_filename
                     or details.get("File Name", f"sendkaro_{transfer_id}.zip"))

            # Clean & ensure extension
            fname = re.sub(r'[^\w\.-]+', '_', fname).strip('_')
            if not Path(fname).suffix:
                fname += ".zip"   # very common

            path = os.path.join(output_dir, fname)

            with open(path, "wb") as f:
                for chunk in resp.iter_content(128 * 1024):
                    if chunk:
                        f.write(chunk)

        return path, fname

    except requests.HTTPError as e:
        return f"HTTP {e.response.status_code}: {e.response.text[:250]}"
    except Exception as e:
        return f"Download failed: {type(e).__name__}: {str(e)}"