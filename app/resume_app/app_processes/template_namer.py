import uuid, os

def gen_rand_name():
    code = str(uuid.uuid4())
    return code

i = 1
BASE = "app/resume_app/templates/resume_templates"
while i < 5:
    code = gen_rand_name()
    os.rename(f"{BASE}/{i}.html", f"{BASE}/{code}.html")
    i = i + 1
    
print("done!")