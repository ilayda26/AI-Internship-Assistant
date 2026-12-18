from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy import select, or_, delete
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from auth import get_current_user, get_student_profile, format_evidence
from database import get_db
from security import hash_password
from models import (
    User, StudentProfile, CompanyProfile, Opportunity, Skill,
    OpportunitySkill, StudentSkill, SkillEvidence, Application
)
from career_schemas import (
    CompanyRegister, CompanyUpdate, JobInput, ExternalJobInput,
    SimulationInput, TrackInput, StudentApplicationUpdate,
    CompanyApplicationUpdate
)
from matching import calculate_match
from cv import snapshot_cv, local_file, remove_pdf
from ai_service import generate_guidance
from ai_service import generate_guidance

router = APIRouter()

TRACKING = {"saved", "planned"}
EMPLOYER_STATES = {
    "applied", "submitted", "under review", "interview",
    "rejected", "offer received", "withdrawn"
}
ALLOWED_TRANSITIONS = {
    "applied": {"under review", "interview", "rejected", "offer received"},
    "submitted": {"under review", "interview", "rejected", "offer received"},
    "under review": {"interview", "rejected", "offer received"},
    "interview": {"rejected", "offer received"}
}


def utc_now():
    return datetime.now(timezone.utc)


def company_profile(user, db):
    if user.role != "company":
        raise HTTPException(403, "Company access required.")
    company = db.scalar(select(CompanyProfile).where(CompanyProfile.user_id == user.id))
    if not company:
        raise HTTPException(404, "Company profile not found.")
    return company


def company_dict(company):
    return {
        "id": company.id, "company_name": company.company_name,
        "description": company.description, "website": company.website,
        "location": company.location
    }


def active(job):
    return job.is_active and (job.deadline is None or job.deadline >= date.today())


def find_job(job_id, db, active_only=True):
    job = db.get(Opportunity, job_id)
    if not job or (active_only and not active(job)):
        raise HTTPException(404, "Opportunity not found.")
    return job


def owned_job(job_id, user, db):
    company = company_profile(user, db)
    job = find_job(job_id, db, active_only=False)
    if job.company_id != company.id:
        raise HTTPException(404, "Opportunity not found.")
    return job


def requirements(job_id, db):
    rows = db.execute(
        select(OpportunitySkill, Skill).join(Skill, OpportunitySkill.skill_id == Skill.id)
        .where(OpportunitySkill.opportunity_id == job_id).order_by(Skill.name)
    ).all()
    return [
        {"skill_id": skill.id, "name": skill.name,
         "is_required": link.is_required, "importance": link.importance}
        for link, skill in rows
    ]


def job_dict(job, db):
    return {
        "id": job.id, "title": job.title, "description": job.description,
        "company_id": job.company_id,
        "company_name": job.company.company_name if job.company else job.external_company_name,
        "location": job.location, "employment_type": job.employment_type,
        "workplace_type": job.workplace_type, "source_type": job.source_type,
        "application_method": job.application_method, "application_url": job.application_url,
        "is_active": active(job), "deadline": job.deadline,
        "last_checked_at": job.last_checked_at,
        "created_at": job.created_at, "skills": requirements(job.id, db)
    }


def validate_skills(data, db):
    ids = {item.skill_id for item in data.skills}
    found = set(db.scalars(select(Skill.id).where(Skill.id.in_(ids))).all())
    if found != ids:
        raise HTTPException(400, "Unknown skill ID.")


def write_job(job, data, db):
    job.title = data.title
    job.description = data.description
    job.location = data.location
    job.employment_type = data.employment_type
    job.workplace_type = data.workplace_type
    job.application_method = data.application_method
    job.application_url = str(data.application_url) if data.application_url else None
    job.deadline = data.deadline
    db.add(job)
    db.flush()
    db.execute(delete(OpportunitySkill).where(OpportunitySkill.opportunity_id == job.id))
    for item in data.skills:
        db.add(OpportunitySkill(opportunity_id=job.id, **item.model_dump()))


def student_match_data(profile, db):
    rows = db.execute(
        select(StudentSkill, Skill).join(Skill, StudentSkill.skill_id == Skill.id)
        .where(StudentSkill.student_id == profile.id)
    ).all()
    evidence_rows = db.scalars(
        select(SkillEvidence).join(StudentSkill, SkillEvidence.student_skill_id == StudentSkill.id)
        .where(StudentSkill.student_id == profile.id)
    ).all()
    evidence_by_id = {}
    for item in evidence_rows:
        evidence_by_id.setdefault(item.student_skill_id, []).append(format_evidence(item))

    candidate = {}
    # Do not use name, email, university identity or graduation year in matching.
    professional_text = [profile.degree_program or ""]
    for link, skill in rows:
        evidence = evidence_by_id.get(link.id, [])
        candidate[skill.id] = {"name": skill.name, "evidence": evidence}
        professional_text.append(skill.name)
        for item in evidence:
            professional_text.extend([item["title"], item["description"] or ""])
    return candidate, " ".join(professional_text)


def job_match(job, db, candidate, profile_text):
    reqs = requirements(job.id, db)
    job_text = " ".join([job.title, job.description] + [s["name"] for s in reqs])
    return calculate_match(reqs, candidate, profile_text, job_text)


@router.post("/companies/register", tags=["Companies"], status_code=201)
def register_company(data: CompanyRegister, db: Session = Depends(get_db)):
    email = str(data.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "This email is already registered.")

    try:
        user = User(email=email, password_hash=hash_password(data.password), role="company")
        db.add(user)
        db.flush()
        company = CompanyProfile(user_id=user.id, company_name=data.company_name)
        db.add(company)
        db.commit()
        return {"id": user.id, "email": user.email, "role": user.role, "company": company_dict(company)}
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "This email is already registered.")


@router.get("/companies/me", tags=["Companies"])
def my_company(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return company_dict(company_profile(user, db))


@router.put("/companies/me", tags=["Companies"])
def update_company(data: CompanyUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = company_profile(user, db)
    company.company_name = data.company_name
    company.description = data.description
    company.website = str(data.website) if data.website else None
    company.location = data.location
    db.commit()
    return company_dict(company)


@router.post("/opportunities", tags=["Opportunities"], status_code=201)
def create_job(data: JobInput, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = company_profile(user, db)
    validate_skills(data, db)
    job = Opportunity(company_id=company.id, source_type="company", is_active=True)
    write_job(job, data, db)
    db.commit()
    return job_dict(job, db)


@router.get("/companies/me/opportunities", tags=["Companies"])
def company_jobs(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = company_profile(user, db)
    jobs = db.scalars(select(Opportunity).where(Opportunity.company_id == company.id).order_by(Opportunity.created_at.desc())).all()
    return [job_dict(job, db) for job in jobs]


@router.get("/opportunities", tags=["Opportunities"])
def list_jobs(
    search: str | None = Query(None, max_length=200),
    location: str | None = Query(None, max_length=150),
    employment_type: str | None = None,
    workplace_type: str | None = None,
    db: Session = Depends(get_db)
):
    stmt = select(Opportunity).where(
        Opportunity.is_active.is_(True),
        or_(Opportunity.deadline.is_(None), Opportunity.deadline >= date.today())
    )
    if search:
        stmt = stmt.where(or_(
            Opportunity.title.ilike(f"%{search}%"),
            Opportunity.description.ilike(f"%{search}%")
        ))
    if location:
        stmt = stmt.where(Opportunity.location.ilike(f"%{location}%"))
    if employment_type:
        stmt = stmt.where(Opportunity.employment_type == employment_type)
    if workplace_type:
        stmt = stmt.where(Opportunity.workplace_type == workplace_type)

    jobs = db.scalars(stmt.order_by(Opportunity.created_at.desc()).limit(200)).all()
    return [job_dict(job, db) for job in jobs]


@router.get("/opportunities/{job_id}", tags=["Opportunities"])
def get_job(job_id: int, db: Session = Depends(get_db)):
    return job_dict(find_job(job_id, db), db)


@router.put("/opportunities/{job_id}", tags=["Opportunities"])
def update_job(job_id: int, data: JobInput, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = owned_job(job_id, user, db)
    validate_skills(data, db)
    if job.application_method != data.application_method:
        existing = db.scalar(select(Application.id).where(Application.opportunity_id == job.id).limit(1))
        if existing:
            raise HTTPException(409, "Application method cannot change after tracking or submission.")
    write_job(job, data, db)
    db.commit()
    return job_dict(job, db)


@router.patch("/opportunities/{job_id}/close", tags=["Opportunities"])
def close_job(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = owned_job(job_id, user, db)
    job.is_active = False
    db.commit()
    return {"message": "Opportunity closed."}


@router.post("/admin/external-opportunities", tags=["Administration"], status_code=201)
def curate_external(data: ExternalJobInput, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role != "admin":
        raise HTTPException(403, "Admin access required.")
    if db.scalar(select(Opportunity).where(Opportunity.source_type == "external", Opportunity.application_url == str(data.application_url))):
        raise HTTPException(409, "External listing already exists.")
    validate_skills(data, db)
    job = Opportunity(
        source_type="external", external_company_name=data.company_name,
        is_active=True, last_checked_at=utc_now()
    )
    write_job(job, data, db)
    db.commit()
    return job_dict(job, db)


@router.patch("/admin/opportunities/{job_id}/close", tags=["Administration"])
def admin_close(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.role != "admin":
        raise HTTPException(403, "Admin access required.")
    job = find_job(job_id, db, active_only=False)
    job.is_active = False
    db.commit()
    return {"message": "Opportunity closed."}


@router.get("/matching/recommendations", tags=["AI Matching"])
def recommendations(
    limit: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    candidate, profile_text = student_match_data(profile, db)
    jobs = db.scalars(select(Opportunity).where(
        Opportunity.is_active.is_(True),
        or_(Opportunity.deadline.is_(None), Opportunity.deadline >= date.today())
    )).all()
    ranked = []
    for job in jobs:
        match = job_match(job, db, candidate, profile_text)
        ranked.append({"opportunity": job_dict(job, db), "match": match})
    ranked.sort(key=lambda row: (-row["match"]["score"], row["opportunity"]["id"]))
    return ranked[:limit]


@router.get("/matching/{job_id}", tags=["AI Matching"])
def match_job(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_student_profile(user, db)
    candidate, profile_text = student_match_data(profile, db)
    job = find_job(job_id, db)
    return {"opportunity_id": job.id, **job_match(job, db, candidate, profile_text)}


@router.post("/matching/{job_id}/simulate", tags=["AI Matching"])
def simulate(job_id: int, data: SimulationInput, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_student_profile(user, db)
    candidate, profile_text = student_match_data(profile, db)
    job = find_job(job_id, db)
    before = job_match(job, db, candidate, profile_text)

    # The hypothetical profile is only an in-memory copy.
    scenario = dict(candidate)
    skill_ids = set(data.skill_ids)
    skills = db.scalars(select(Skill).where(Skill.id.in_(skill_ids))).all()
    if len(skills) != len(skill_ids):
        raise HTTPException(400, "Unknown skill ID.")
    additions = []
    for skill in skills:
        if skill.id not in scenario:
            scenario[skill.id] = {"name": skill.name, "evidence": [], "hypothetical": True}
            additions.append(skill.name)

    after = job_match(job, db, scenario, " ".join([profile_text] + additions))
    return {
        "before": before, "after": after, "hypothetical_skills": additions,
        "score_change": round(after["score"] - before["score"], 1),
        "profile_changed": False
    }


def application_dict(app, db, include_notes=True):
    job = db.get(Opportunity, app.opportunity_id)
    result = {
        "id": app.id, "opportunity_id": app.opportunity_id,
        "status": app.status, "application_type": app.application_type,
        "applied_at": app.applied_at, "has_cv": bool(app.cv_file_path),
        "opportunity": job_dict(job, db)
    }
    if include_notes:
        result["notes"] = app.notes
    return result


@router.post("/applications/{job_id}", tags=["Applications"], status_code=201)
def create_application(job_id: int, data: TrackInput, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_student_profile(user, db)
    job = find_job(job_id, db)
    if db.scalar(select(Application).where(Application.student_id == profile.id, Application.opportunity_id == job.id)):
        raise HTTPException(409, "This opportunity is already in your applications. Update that record instead.")

    key = None
    if data.status == "applied" and job.application_method == "internal":
        key = snapshot_cv(data.cv_source, profile, user, db)
    if data.cv_source and (job.application_method != "internal" or data.status != "applied"):
        raise HTTPException(400, "CV selection is only for internal submission.")

    app = Application(
        student_id=profile.id, opportunity_id=job.id, status=data.status,
        application_type=job.application_method, notes=data.notes,
        applied_at=utc_now() if data.status == "applied" else None,
        cv_file_path=key
    )
    try:
        db.add(app)
        db.commit()
    except IntegrityError:
        db.rollback()
        remove_pdf(key)
        raise HTTPException(409, "Application already exists.")
    except Exception:
        db.rollback()
        remove_pdf(key)
        raise
    return application_dict(app, db)


@router.get("/applications", tags=["Applications"])
def my_applications(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_student_profile(user, db)
    apps = db.scalars(select(Application).where(Application.student_id == profile.id).order_by(Application.id.desc())).all()
    return [application_dict(app, db) for app in apps]


def own_application(app_id, user, db):
    profile = get_student_profile(user, db)
    app = db.get(Application, app_id)
    if not app or app.student_id != profile.id:
        raise HTTPException(404, "Application not found.")
    return profile, app


@router.post("/applications/{app_id}/submit", tags=["Applications"])
def submit_saved(
    app_id: int, data: TrackInput, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile, app = own_application(app_id, user, db)
    job = find_job(app.opportunity_id, db)
    if data.status != "applied" or app.status not in TRACKING:
        raise HTTPException(409, "Only saved or planned applications can be submitted.")
    if app.application_type != job.application_method:
        raise HTTPException(409, "Application method changed.")
    if job.application_method == "external" and data.cv_source:
        raise HTTPException(400, "External applications do not submit CVs here.")

    key = snapshot_cv(data.cv_source, profile, user, db) if job.application_method == "internal" else None
    app.status = "applied"
    app.applied_at = utc_now()
    app.cv_file_path = key
    if data.notes is not None:
        app.notes = data.notes
    try:
        db.commit()
    except Exception:
        db.rollback()
        remove_pdf(key)
        raise
    return application_dict(app, db)


@router.patch("/applications/{app_id}", tags=["Applications"])
def update_application(app_id: int, data: StudentApplicationUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _, app = own_application(app_id, user, db)
    new_status = data.status

    if new_status and new_status != app.status:
        if app.status in TRACKING:
            if new_status not in TRACKING:
                raise HTTPException(400, "Use the submit endpoint to confirm an application.")
        elif app.application_type == "internal":
            if new_status != "withdrawn" or app.status not in {"applied", "submitted", "under review", "interview", "offer received"}:
                raise HTTPException(403, "Internal application status is managed by the company.")
        elif new_status in TRACKING:
            raise HTTPException(400, "A confirmed external application cannot return to saved status.")
        app.status = new_status

    if "notes" in data.model_fields_set:
        app.notes = data.notes

    db.commit()
    return application_dict(app, db)


@router.delete("/applications/{app_id}", tags=["Applications"])
def delete_tracking(app_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _, app = own_application(app_id, user, db)
    if app.status not in TRACKING:
        raise HTTPException(409, "Only saved or planned records can be deleted.")
    db.delete(app)
    db.commit()
    return {"message": "Tracking record removed."}


def employer_application(app_id, user, db):
    app = db.get(Application, app_id)
    if not app or app.application_type != "internal" or app.status not in EMPLOYER_STATES:
        raise HTTPException(404, "Application not found.")
    job = owned_job(app.opportunity_id, user, db)
    return app, job


@router.get("/companies/me/opportunities/{job_id}/applications", tags=["Companies"])
def applicants(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = owned_job(job_id, user, db)
    apps = db.scalars(select(Application).where(
        Application.opportunity_id == job.id, Application.application_type == "internal",
        Application.status.in_(EMPLOYER_STATES)
    ).order_by(Application.id)).all()
    result = []
    for app in apps:
        profile = db.get(StudentProfile, app.student_id)
        candidate, profile_text = student_match_data(profile, db)
        result.append({
            "application": application_dict(app, db, include_notes=False),
            "candidate": {
                "id": profile.id, "full_name": profile.full_name,
                "university": profile.university, "degree_program": profile.degree_program
            },
            "match": job_match(job, db, candidate, profile_text)
        })
    return result


@router.patch("/companies/me/applications/{app_id}", tags=["Companies"])
def change_applicant_status(app_id: int, data: CompanyApplicationUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app, _ = employer_application(app_id, user, db)
    if data.status != app.status and data.status not in ALLOWED_TRANSITIONS.get(app.status, set()):
        raise HTTPException(409, "Invalid application status transition.")
    app.status = data.status
    db.commit()
    return application_dict(app, db, include_notes=False)


@router.get("/companies/me/applications/{app_id}/cv", tags=["Companies"])
def applicant_cv(app_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    app, _ = employer_application(app_id, user, db)
    return FileResponse(local_file(app.cv_file_path), media_type="application/pdf", filename="candidate-cv.pdf")


@router.get("/matching/{job_id}/cv-suggestions", tags=["AI Matching"])
def cv_suggestions(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_student_profile(user, db)
    candidate, profile_text = student_match_data(profile, db)
    job = find_job(job_id, db)
    result = job_match(job, db, candidate, profile_text)
    suggestions = []
    for item in result["evidence_map"]:
        if item["status"] == "evidence_supported":
            suggestions.append({
                "skill": item["name"],
                "action": "Consider highlighting relevant existing evidence.",
                "sources": [e["title"] for e in item["evidence"]]
            })
        else:
            suggestions.append({
                "skill": item["name"], "action": item["suggestion"], "sources": []
            })
    return {"suggestions": suggestions, "cv_modified": False}

@router.post(
    "/matching/{job_id}/ai-guidance",
    tags=["AI Matching"]
)
def ai_guidance(
    job_id: int,
    allow_external_ai: bool = False,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)

    candidate, profile_text = student_match_data(
        profile, db
    )

    job = find_job(job_id, db)

    match = job_match(
        job,
        db,
        candidate,
        profile_text
    )

    return generate_guidance(
        match,
        allow_external_ai
    )