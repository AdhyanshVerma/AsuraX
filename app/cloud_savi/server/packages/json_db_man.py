import json

def load_json(path):
    with open(path, "r") as f:
        return json.load(f)
    
def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)
        
        
def make_json_files(path: str):
    with open(path, "w") as f:
        json.dump([], f)