'''
AsuraX server app
'''

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.requests import Request
from fastapi.responses import *

import os, subprocess

from app.resume_app.server import server as server_resume_app__
from app.cloud_savi.server import server as server_cloud_savi__



class AsuraX_Info:
    __version__ = '1.0'
    __title__ = "AsuraX"



app = FastAPI(title=AsuraX_Info.__title__,version=AsuraX_Info.__version__)
templates = Jinja2Templates("templates")
app.mount('/static',StaticFiles(directory="static"))
WORKING_DIR = "uploads"
P = "mypass123"
C = "this-should-br-a-long-code"



@app.get('/')
def home_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})



# Some imp pages

@app.get('/about')
def about_page(request: Request):
    return templates.TemplateResponse("about.html", {"request": request})

@app.get('/dev-me')
def developer_page(request: Request):
    return templates.TemplateResponse("developer.html", {"request": request})

@app.get('/privacy-policy')
def privacy_policy_page(request: Request):
    return templates.TemplateResponse("privacy-policy.html", {"request": request})




# Some imp functions

# @app.get('/admin-{code}')
# def privacy_policy_page(request: Request, code: str):
#     if code==C:
#         return templates.TemplateResponse("__admin__.html", {"request": request})
    
#     else:
#         return JSONResponse({"error": "Wrong Password"}, status_code=401)



# @app.post("/admin/upload")
# async def upload_file(file: UploadFile = File(...), path: str = Form(...), password: str = Form(...)):
#     file_path = os.path.join(WORKING_DIR, file.filename)
    
#     if path==None or path=='':
#         path = 'routes'
    
#     if password==P:
#         # Save file
#         with open(file_path, "wb") as f:
#             f.write(await file.read())
            
#         subprocess.run(["move", file_path, path])
        
#         with open("main.py", 'r') as f:
#             data = f.read()
            
#         m = f'''
        
        
#         from routes import {file.filename}     
#         app.include_router({file.filename})
#         '''
        
#         #Fix By Ai
            
#         data.join(m)
            
#         return JSONResponse({
#             "status": "success",
#             "filename": file.filename,
#             "download_url": f"/download?filename={file.filename}"
#         })
        
#     else:
#         return JSONResponse({"error": "Wrong Password"}, status_code=401)
    


# @app.get("/admin/delete/{path}")
# def de(path: str):
#     file_path = os.path.join(WORKING_DIR, path)

#     if not os.path.exists(file_path):
#         return JSONResponse({"error": "File not found"}, status_code=404)

#     else:
#         os.remove(file_path)
#         return JSONResponse({200: "File deletes"}, status_code=200)
    
 






app.include_router(server_resume_app__.resume_app)
app.include_router(server_cloud_savi__.cloud_savi_app)