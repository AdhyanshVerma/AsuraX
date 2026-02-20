from fastapi import APIRouter, Request, UploadFile, File, Form, Body
from fastapi.responses import JSONResponse, FileResponse
from fastapi.templating import Jinja2Templates

import shutil
import os
import uuid
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.resume_app.server import templates__resume_app__
from .packages import uploader, json_db_man, downloader

cloud_savi_app = APIRouter(prefix="/cloud-savi")
templates = Jinja2Templates("app/cloud_savi/templates")

# Constants
DB_PATH = "data/cloud_savi/uploads_data.json"
TEMP_DIR = "data/cloud_savi/temp"
DOWNLOADS_DIR = "data/cloud_savi/downloads"
DOWNLOADS_DB_PATH = "data/cloud_savi/downloads_data.json"

# Ensure temp and downloads dirs exist
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

# Ensure DB exists
if not os.path.exists(DB_PATH):
    json_db_man.make_json_files(DB_PATH)

if not os.path.exists(DOWNLOADS_DB_PATH):
    json_db_man.make_json_files(DOWNLOADS_DB_PATH)

class PayExtendRequest(BaseModel):
    file_id: str

class DeleteRequest(BaseModel):
    file_id: str

@cloud_savi_app.get('/')
def root(request: Request):
    return templates.TemplateResponse("cloud_storage.html", {"request": request})

@cloud_savi_app.get('/list')
def list_files():
    try:
        data = json_db_man.load_json(DB_PATH)
        
        valid_files = []
        now = datetime.now()
        
        for file in data:
            try:
                upload_date = datetime.fromisoformat(file['upload_date'])
                is_premium = file.get('is_premium', False)
                validity_days = 7 if is_premium else 2
                expiry_date = upload_date + timedelta(days=validity_days)
                
                hours_left = (expiry_date - now).total_seconds() / 3600
                
                file['expires_in_hours'] = int(hours_left)
                
                if hours_left > -24: # Keep for 1 day after expiry
                    valid_files.append(file)
            except ValueError:
                continue # Skip malformed dates
                
        # Sort by upload date desc
        valid_files.sort(key=lambda x: x['upload_date'], reverse=True)
        return valid_files
    except Exception as e:
        print(f"Error listing files: {e}")
        return []

@cloud_savi_app.post('/upload')
async def upload_file(file: UploadFile = File(...)):
    try:


        # Save temporarily
        temp_path = os.path.join(TEMP_DIR, f"{uuid.uuid4()}_{file.filename}")
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Upload to SendKaro
        try:
             link = uploader.upload(temp_path)
        except Exception as e:
             if os.path.exists(temp_path):
                os.remove(temp_path)
             return JSONResponse({"success": False, "message": f"Upload service failed: {str(e)}"}, status_code=502)
        
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        # Save metadata
        file_id = str(uuid.uuid4())
        record = {
            "id": file_id,
            "filename": file.filename,
            "upload_date": datetime.now().isoformat(),
            "is_premium": False,
            "link": link
        }
        
        data = json_db_man.load_json(DB_PATH)
        data.append(record)
        json_db_man.save_json(DB_PATH, data)
        
        return {"success": True, "file": record}
        
    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)}, status_code=500)

@cloud_savi_app.post('/pay-extend')
async def pay_extend(req: PayExtendRequest):
    try:
        data = json_db_man.load_json(DB_PATH)
        found = False
        for file in data:
            if file['id'] == req.file_id:
                file['is_premium'] = True
                found = True
                break
        
        if not found:
            return JSONResponse({"success": False, "message": "File not found"}, status_code=404)
            
        json_db_man.save_json(DB_PATH, data)
        return {"success": True}
        
    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)}, status_code=500)

@cloud_savi_app.post('/delete')
async def delete_file(req: DeleteRequest):
    try:
        data = json_db_man.load_json(DB_PATH)
        new_data = [file for file in data if file['id'] != req.file_id]
        
        if len(new_data) == len(data):
             return JSONResponse({"success": False, "message": "File not found"}, status_code=404)
        
        json_db_man.save_json(DB_PATH, new_data)
        return {"success": True}
        
    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)}, status_code=500)
    


def log_download(file_id, filename):
    try:
        if not os.path.exists(DOWNLOADS_DB_PATH):
             json_db_man.make_json_files(DOWNLOADS_DB_PATH)
        
        data = json_db_man.load_json(DOWNLOADS_DB_PATH)
        data.append({
            "file_id": file_id,
            "filename": filename,
            "download_date": datetime.now().isoformat()
        })
        json_db_man.save_json(DOWNLOADS_DB_PATH, data)
    except Exception as e:
        print(f"Error logging download: {e}")

@cloud_savi_app.get('/download/{file_id}')
async def download_proxy(file_id: str):
    try:
        data = json_db_man.load_json(DB_PATH)
        target_file = next((f for f in data if f['id'] == file_id), None)
        
        if not target_file:
             return JSONResponse({"success": False, "message": "File not found"}, status_code=404)
        
        link = target_file['link']
        
        result = downloader.download(
            url_or_details=link,
            output_dir=DOWNLOADS_DIR,
            custom_filename=target_file['filename'],
            prefer_single=True
        )
        
        final_path = None
        final_name = None
        
        if isinstance(result, tuple):
             final_path, final_name = result
        elif isinstance(result, str):
             if os.path.exists(result):
                  final_path = result
                  final_name = os.path.basename(result)
             else:
                  return JSONResponse({"success": False, "message": f"Download failed: {result}"}, status_code=500)
        
        if final_path and os.path.exists(final_path):
             log_download(file_id, final_name)
             return FileResponse(final_path, filename=final_name)
             
        return JSONResponse({"success": False, "message": "Unknown download result"}, status_code=500)

    except Exception as e:
        return JSONResponse({"success": False, "message": str(e)}, status_code=500)
    
    
@cloud_savi_app.get('/login')
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})