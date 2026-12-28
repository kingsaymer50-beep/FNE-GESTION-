import json
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from jose import jwt, JWTError
from .db import Base, engine, get_db
from .models import User, CandidateProfile, CompanyProfile, Job, Application
from .schemas import BootstrapIn, RegisterIn, LoginIn, JobIn, CandidateIn, CompanyIn
from .security import hash_password, verify_password, make_token, SECRET, ALGORITHM

Base.metadata.create_all(bind=engine)
app = FastAPI(title="FNE Gestion API", version="0.1.0", description="Socle de plateforme emploi et recrutement", docs_url="/docs", redoc_url="/redoc")
cors_origins = [origin.strip() for origin in __import__("os").getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:8000").split(",") if origin.strip()]
app.add_middleware(CORSMiddleware, allow_origins=cors_origins, allow_credentials=False, allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"], allow_headers=["Authorization", "Content-Type"])

def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Authentification requise")
    try:
        payload = jwt.decode(authorization[7:], SECRET, algorithms=[ALGORITHM])
        user = db.get(User, int(payload["sub"]))
        if not user or not user.active: raise HTTPException(401, "Compte indisponible")
        return user
    except (JWTError, ValueError, KeyError):
        raise HTTPException(401, "Jeton invalide ou expiré")

def require(*roles):
    def guard(user: User = Depends(current_user)):
        if user.role not in roles: raise HTTPException(403, "Autorisation insuffisante")
        return user
    return guard

@app.get("/health")
def health(): return {"status": "ok"}

@app.post("/auth/bootstrap")
def bootstrap(data: BootstrapIn, db: Session = Depends(get_db)):
    # Création unique du Super Administrateur, sans compte ni mot de passe prédéfini.
    if db.scalar(select(func.count(User.id)).where(User.role == "superadmin")):
        raise HTTPException(409, "Le Super Administrateur existe déjà.")
    if db.scalar(select(User).where(User.email == data.email.lower())):
        raise HTTPException(409, "Cette adresse e-mail est déjà utilisée.")
    user = User(full_name=data.full_name, email=data.email.lower(), phone=data.phone,
                password_hash=hash_password(data.password), role="superadmin")
    db.add(user); db.commit(); db.refresh(user)
    return {"message": "Compte Super Administrateur créé", "user_id": user.id}

@app.post("/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email.lower())):
        raise HTTPException(409, "Adresse e-mail déjà utilisée")
    user = User(full_name=data.full_name, email=data.email.lower(), phone=data.phone,
                password_hash=hash_password(data.password), role=data.role)
    db.add(user); db.commit(); db.refresh(user)
    if data.role == "candidate":
        db.add(CandidateProfile(user_id=user.id))
    else:
        db.add(CompanyProfile(user_id=user.id, legal_name=data.full_name))
    db.commit()
    return {"message": "Compte créé. Complétez votre profil.", "user_id": user.id}

@app.post("/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not user.active or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Identifiants incorrects")
    return {"access_token": make_token(user.id, user.role), "token_type": "bearer",
            "user": {"id": user.id, "name": user.full_name, "role": user.role}}

@app.get("/me")
def me(user: User = Depends(current_user)):
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "phone": user.phone, "role": user.role}

@app.put("/candidate/profile")
def update_candidate(data: CandidateIn, user: User = Depends(require("candidate")), db: Session = Depends(get_db)):
    p = db.scalar(select(CandidateProfile).where(CandidateProfile.user_id == user.id))
    if not p: p = CandidateProfile(user_id=user.id); db.add(p)
    for k,v in data.model_dump().items():
        if k == "personality_answers": v = json.dumps(v, ensure_ascii=False) if v is not None else None
        setattr(p,k,v)
    db.commit()
    return {"message": "Profil candidat enregistré"}

@app.put("/company/profile")
def update_company(data: CompanyIn, user: User = Depends(require("company")), db: Session = Depends(get_db)):
    p = db.scalar(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not p: p = CompanyProfile(user_id=user.id, legal_name=data.legal_name); db.add(p)
    for k,v in data.model_dump().items(): setattr(p,k,v)
    db.commit()
    return {"message": "Profil entreprise enregistré, en attente de vérification"}

@app.post("/jobs")
def create_job(data: JobIn, user: User = Depends(require("company")), db: Session = Depends(get_db)):
    co = db.scalar(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not co: raise HTTPException(400, "Complétez le profil entreprise")
    job = Job(company_id=co.id, **data.model_dump(), status="pending")
    db.add(job); db.commit(); db.refresh(job)
    return {"id": job.id, "status": job.status, "message": "Offre envoyée pour validation"}

@app.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    rows = db.scalars(select(Job).where(Job.status == "approved").order_by(Job.created_at.desc())).all()
    return [{"id":j.id,"title":j.title,"description":j.description,"location":j.location,
             "contract_type":j.contract_type,"vacancies":j.vacancies,"requirements":j.requirements} for j in rows]

@app.post("/jobs/{job_id}/apply")
def apply(job_id: int, user: User = Depends(require("candidate")), db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job or job.status != "approved": raise HTTPException(404, "Offre indisponible")
    exists = db.scalar(select(Application).where(Application.job_id==job_id, Application.candidate_id==user.id))
    if exists: raise HTTPException(409, "Vous avez déjà candidaté")
    appn = Application(job_id=job_id, candidate_id=user.id)
    db.add(appn); db.commit()
    return {"message": "Candidature transmise"}

@app.get("/admin/overview")
def admin_overview(user: User = Depends(require("superadmin","admin")), db: Session = Depends(get_db)):
    return {"users": db.scalar(select(func.count(User.id))) or 0,
            "candidates": db.scalar(select(func.count(User.id)).where(User.role=="candidate")) or 0,
            "companies": db.scalar(select(func.count(User.id)).where(User.role=="company")) or 0,
            "pending_jobs": db.scalar(select(func.count(Job.id)).where(Job.status=="pending")) or 0}

@app.get("/admin/users")
def admin_users(user: User = Depends(require("superadmin","admin")), db: Session = Depends(get_db)):
    rows = db.scalars(select(User).order_by(User.created_at.desc())).all()
    return [{"id":u.id,"name":u.full_name,"email":u.email,"role":u.role,"active":u.active} for u in rows]

@app.post("/admin/jobs/{job_id}/decision")
def decide_job(job_id: int, decision: str, user: User = Depends(require("superadmin","admin")), db: Session = Depends(get_db)):
    if decision not in ("approved","rejected"): raise HTTPException(400, "Décision invalide")
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, "Offre introuvable")
    job.status = decision; db.commit()
    return {"message": "Décision enregistrée", "status": decision}

@app.post("/admin/admins")
def create_admin(data: BootstrapIn, user: User = Depends(require("superadmin")), db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email.lower())):
        raise HTTPException(409, "Adresse e-mail déjà utilisée")
    new = User(full_name=data.full_name, email=data.email.lower(), phone=data.phone,
               password_hash=hash_password(data.password), role="admin")
    db.add(new); db.commit(); db.refresh(new)
    return {"id": new.id, "message": "Administrateur secondaire créé"}

@app.get("/admin/candidates")
def admin_candidates(user: User = Depends(require("superadmin","admin")), db: Session = Depends(get_db)):
    rows = db.scalars(select(User).where(User.role=="candidate")).all()
    return [{"id":u.id,"name":u.full_name,"email":u.email} for u in rows]

@app.get("/admin/companies")
def admin_companies(user: User = Depends(require("superadmin","admin")), db: Session = Depends(get_db)):
    rows = db.scalars(select(CompanyProfile)).all()
    return [{"id":c.id,"user_id":c.user_id,"name":c.legal_name,"sector":c.sector,"city":c.city,"status":c.verification_status} for c in rows]
