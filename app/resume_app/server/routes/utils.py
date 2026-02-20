import json
import os
import uuid
from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.requests import Request
from fastapi.responses import *

from app.resume_app.app_processes.json_man import load_json, save_json

from .. import templates__resume_app__


resume_app_utils = APIRouter(prefix='/utils')
DIR = "app/resume_app/resume_templates/"
CODE = "123"



        
        
@resume_app_utils.get('/{code}')
def root(request: Request, code: str):
    cdwa = CODE
    if code==cdwa:
        return templates__resume_app__.TemplateResponse("utils/index.html", {"request": request})
    
    else:
        return RedirectResponse('/')

@resume_app_utils.post('/add-templates')
async def add_templates(file: UploadFile = File(...)):
    # C:\Users\Adhyansh Verma\Desktop\My Company\New folder (4)\AsuraX\app\resume_app\resume_templates
    file_path = os.path.join(DIR, file.filename)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())
        
    data = load_json("data/templates_resume_app__/ids.json")
    code = str(uuid.uuid4())
    code = code + ".html"
    n = DIR + code
    
    os.rename(file_path, n)
    
    data.append({
        "id": code,
        "name_by_user": file.filename,
        "path_current": "resume_templates" + code
    })

    save_json("data/templates_resume_app__/ids.json", data)    
    
    return JSONResponse({
        "status": "success",
        "id": code,
        "filename_was": file.filename,
    })
    

# @resume_app_utils.post("/add-templates")
# async def upload_file(file: UploadFile = Form(...)):
#     file_path = os.path.join(DIR, file.filename)

#     # Save file
#     with open(file_path, "wb") as f:
#         f.write(await file.read())

#     return JSONResponse({
#         "status": "success",
#         "filename": file.filename,
#         "download_url": f"/download?filename={file.filename}"
#     })
    
    
@resume_app_utils.get("/download-490e-8278-f/template/{id}")
def download_file(id: str):
    file_path = os.path.join("uploads", id)

    if not os.path.exists(file_path):
        return JSONResponse({"error": "File not found"}, status_code=404)

    return FileResponse(
        file_path,
        media_type="application/octet-stream",
        id=id,
    )