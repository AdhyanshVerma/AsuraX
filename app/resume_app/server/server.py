from fastapi.requests import Request
from fastapi.responses import *

from app.resume_app.app_processes.json_man import load_json

from .routes import utils

from . import resume_app, templates__resume_app__
import os

DIR = "app/resume_app/resume_templates"


@resume_app.get('/')
def resume_app_home(request: Request):
    return templates__resume_app__.TemplateResponse("index.html", {"request": request})

@resume_app.get('/templates')
def resume_app_templates(request: Request):
    return templates__resume_app__.TemplateResponse("templates.html", {"request": request})

@resume_app.get('/login')
def resume_app_login_for_resume(request: Request):
    return templates__resume_app__.TemplateResponse("login.html", {"request": request})

@resume_app.get('/preview-resume/{id}')
def return_preview(id: str):
    file = id + '.html'   
    file_path = os.path.join(DIR, file)
    
    if not os.path.exists(file_path):
        return JSONResponse({"error": "File not found"}, status_code=404)

    else:
        filee = file_path.replace('\\', '/')
        with open(filee, 'r', encoding="utf-8") as f:
            data = f.read()
        return HTMLResponse(data, status_code=200)
    
    

@resume_app.get("/cloud-storage")
def return_cloud_storage_page(request: Request):
    return templates__resume_app__.TemplateResponse('cloud_storage.html', {"request": request})
    
    
    
# @resume_app.get('/templates-more')
# def dis_more_temps():
#     data = load_json("data/templates_resume_app__/ids.json")
    
#     html = ''
#     for all_ids in data:
#         a = all_ids['id']
#         a = a.replace('.html', '')
#         html += f"<li><iframe src='../resume-ai/preview-resume/{a}' frameborder='0' style='width: 450px; height: 550px;'></iframe></li><br><br><br><br><br>" 
        
#         data = """
#         <!DOCTYPE html>
# <html lang="en">

# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>More Templates | AsuraX</title>
#     <link rel="preconnect" href="https://fonts.googleapis.com">
#     <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
#     <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
#     <link rel="stylesheet" href="/static/style.css">
# </head>

# <body>
#     <div class="nav-wrapper">
#         <nav class="nav-glass">
#             <a href="/" class="nav-link">Home</a>
#             <a href="/resume-ai" class="nav-link active">Templates</a>
#         </nav>
#     </div>

#     <div class="container" style="margin-top: 120px; flex: 1;">
#         <div class="glass-container">
#             <h1>More Templates</h1>
#             <p style="margin-bottom: 2rem;">Explore community contributions.</p>
#             <ul>
#                 {{data}}
#             </ul>
#             <div style="margin-top: 2rem;">
#                 <a href="/resume-ai/templates" class="btn-glass">Back to Featured</a>
#             </div>
#         </div>
#     </div>

#     <footer>
#         <div class="container footer-content">
#             <p>© 2026 AsuraX. All rights reserved.</p>
#         </div>
#     </footer>
# </body>

# </html>
#         """
            
#         htmls = data.replace("{{data}}", html)
    
#     return HTMLResponse(htmls, status_code=200)


resume_app.include_router(utils.resume_app_utils)