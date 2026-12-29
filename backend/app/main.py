import json
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Project, Message, Proposal
from .schemas import ProjectCreate, MessageCreate, SectionUpdate
from .mentor import respond, make_direction
from .proposals import draft

Base.metadata.create_all(bind=engine)
app = FastAPI(title="ResearchMate API", version="0.1.0")

def pack(p):
    return {"id":p.id,"title":p.title,"audience":p.audience,"idea":p.idea,"stage":p.stage,
            "direction":p.direction,"approved":bool(p.approved),"profile":json.loads(p.profile_json or "{}"),
            "messages":[{"role":m.role,"content":m.content} for m in p.messages],
            "proposal":json.loads(p.proposal.content_json) if p.proposal else None}

@app.get("/api/health")
def health():
    return {"status":"ok","service":"ResearchMate","version":"0.1.0"}

@app.post("/api/projects")
def create(payload:ProjectCreate, db:Session=Depends(get_db)):
    p=Project(title=payload.title or payload.idea[:65],audience=payload.audience,idea=payload.idea)
    db.add(p);db.flush()
    db.add(Message(project_id=p.id,role="assistant",content="I'd love to help you develop this. Before we shape it into a proposal, let's understand what is driving the idea. What makes this problem worth investigating for you?"))
    db.commit();db.refresh(p)
    return pack(p)

@app.get("/api/projects")
def list_projects(db:Session=Depends(get_db)):
    return [{"id":p.id,"title":p.title,"stage":p.stage} for p in db.query(Project).order_by(Project.updated_at.desc()).all()]

@app.get("/api/projects/{pid}")
def get_project(pid:int,db:Session=Depends(get_db)):
    p=db.get(Project,pid)
    if not p: raise HTTPException(404,"Project not found")
    return pack(p)

@app.post("/api/projects/{pid}/messages")
async def message(pid:int,payload:MessageCreate,db:Session=Depends(get_db)):
    p=db.get(Project,pid)
    if not p: raise HTTPException(404,"Project not found")
    if p.stage!="interview": raise HTTPException(409,"The interview is complete. Review the direction.")
    db.add(Message(project_id=p.id,role="user",content=payload.content));db.flush()
    profile=json.loads(p.profile_json or "{}")
    reply,profile,stage=await respond(p,profile,payload.content)
    p.profile_json=json.dumps(profile,ensure_ascii=False);p.stage=stage
    if stage=="review": p.direction=make_direction(profile)
    db.add(Message(project_id=p.id,role="assistant",content=reply))
    db.commit();db.refresh(p)
    return pack(p)

@app.post("/api/projects/{pid}/approve-direction")
def approve(pid:int,db:Session=Depends(get_db)):
    p=db.get(Project,pid)
    if not p: raise HTTPException(404,"Project not found")
    if p.stage!="review": raise HTTPException(409,"The direction is not ready for approval.")
    p.approved=1;p.stage="proposal";db.commit();db.refresh(p)
    return pack(p)

@app.post("/api/projects/{pid}/proposal")
async def proposal(pid:int,db:Session=Depends(get_db)):
    p=db.get(Project,pid)
    if not p: raise HTTPException(404,"Project not found")
    if not p.approved: raise HTTPException(409,"Approve the research direction first.")
    content=await draft(p,json.loads(p.profile_json or "{}"))
    if p.proposal: p.proposal.content_json=json.dumps(content,ensure_ascii=False)
    else: p.proposal=Proposal(content_json=json.dumps(content,ensure_ascii=False))
    p.stage="draft";db.commit();db.refresh(p)
    return pack(p)

@app.patch("/api/projects/{pid}/proposal/{section}")
def edit_section(pid:int,section:str,payload:SectionUpdate,db:Session=Depends(get_db)):
    p=db.get(Project,pid)
    if not p or not p.proposal: raise HTTPException(404,"Proposal not found")
    content=json.loads(p.proposal.content_json)
    if section not in content: raise HTTPException(404,"Section not found")
    content[section]=payload.content;p.proposal.content_json=json.dumps(content,ensure_ascii=False);db.commit()
    return {"section":section,"content":content[section]}

@app.get("/")
def index():
    return FileResponse(Path(__file__).parent/"static"/"index.html")

app.mount("/static",StaticFiles(directory=Path(__file__).parent/"static"),name="static")
