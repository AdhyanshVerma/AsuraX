from datetime import datetime
import time
from json_db_man import load_json, save_json, make_json_files

from min import gen_api_key

import os, uuid

DIR  = "data/cloud_savi_apis"
FILE = f"{DIR}/apis.json"

os.makedirs(DIR, exist_ok=True)

def store_apis(api: str):
    data = load_json(FILE)
    print(data)
    datea = time.time()
    date = str(datetime.fromtimestamp(datea))
    date1 = datea + 604800
    date1 = str(datetime.fromtimestamp(date1))
    data.append({
        "id": str(uuid.uuid4()),
        "key": api,
        "issee": date,
        "validity-till": date1
    })
    
    save_json(FILE, data)


store_apis(gen_api_key())
