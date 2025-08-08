from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from database import engine
from models import Base
from routers import coaches, projects, ai, funnels, leads, automation

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ADI Coach Alchemy – Business Sales Machine")

app.include_router(coaches.router)
app.include_router(projects.router)
app.include_router(ai.router)
app.include_router(funnels.router)
app.include_router(leads.router)
app.include_router(automation.router)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def root():
    return RedirectResponse("/static/index.html")