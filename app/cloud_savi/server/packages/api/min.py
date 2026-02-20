from datetime import datetime
import uuid, random

def gen_api_key():
    code = str(uuid.uuid4())
    r = random.choice(code)
    code = code.replace(r, str(uuid.uuid4()))
    l = len(code)
    r1 = random.randint(12, l)
    r2 = random.randint(20, l)
    code = code.replace(code[r1:r2], '')
    t = str(datetime.now())
    api = f"cloud-savi_{code}_{t}"
    return api
