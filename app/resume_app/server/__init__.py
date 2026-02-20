from fastapi import APIRouter
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

resume_app = APIRouter(prefix='/resume-ai')
resume_app.mount('/css-or-js/static', StaticFiles(directory="static"))
templates__resume_app__ = Jinja2Templates("app/resume_app/__resume_app__templates")