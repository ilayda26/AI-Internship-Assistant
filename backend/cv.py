from io import BytesIO
from pathlib import Path
from uuid import uuid4
from xml.sax.saxutils import escape

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Response
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from pypdf import PdfReader

from database import get_db
from models import User, StudentProfile, Skill, StudentSkill, SkillEvidence
from auth import get_current_user, get_student_profile
from career_schemas import CVContent

router = APIRouter(prefix="/cv", tags=["CV Management"])
STORAGE = Path(__file__).resolve().parent / "private_cv"
MAX_SIZE = 5 * 1024 * 1024


def local_file(key):
    if not key or Path(key).name != key or not key.endswith(".pdf"):
        raise HTTPException(404, "CV not found.")
    path = STORAGE / key
    if not path.is_file():
        raise HTTPException(404, "CV not found.")
    return path


def save_pdf(data):
    STORAGE.mkdir(parents=True, exist_ok=True)
    key = f"{uuid4().hex}.pdf"
    (STORAGE / key).write_bytes(data)
    return key


def remove_pdf(key):
    if key and Path(key).name == key and key.endswith(".pdf"):
        (STORAGE / key).unlink(missing_ok=True)


def initial_cv(profile, user, db):
    skills = db.scalars(
        select(Skill.name).join(StudentSkill, Skill.id == StudentSkill.skill_id)
        .where(StudentSkill.student_id == profile.id).order_by(Skill.name)
    ).all()
    evidence = db.scalars(
        select(SkillEvidence).join(
            StudentSkill, SkillEvidence.student_skill_id == StudentSkill.id
        ).where(StudentSkill.student_id == profile.id)
    ).all()

    projects = "\n".join(
        f"{item.title}: {item.description or ''}"
        for item in evidence if item.evidence_type.lower() in ("project", "github")
    )
    education = " — ".join(filter(None, [
        profile.university, profile.degree_program,
        str(profile.graduation_year) if profile.graduation_year else None
    ]))
    return CVContent(
        full_name=profile.full_name, email=user.email,
        education=education, summary=profile.bio or "",
        skills=", ".join(skills), projects=projects
    )


def generate_pdf(content):
    stream = BytesIO()
    styles = getSampleStyleSheet()
    accent = colors.HexColor("#245a4c" if content.template == "modern" else "#22334a")
    styles["Title"].textColor = accent
    styles["Heading2"].textColor = accent

    def para(value, style):
        # Escape user content before ReportLab interprets markup.
        return Paragraph(escape(str(value)).replace("\n", "<br/>"), style)

    story = [
        para(content.full_name, styles["Title"]),
        para(content.email, styles["Normal"]),
        Spacer(1, 12)
    ]
    for title, value in [
        ("Profile", content.summary), ("Education", content.education),
        ("Skills", content.skills), ("Experience", content.experience),
        ("Projects", content.projects)
    ]:
        if value.strip():
            story += [
                para(title, styles["Heading2"]),
                para(value, styles["Normal"]),
                Spacer(1, 10)
            ]
    SimpleDocTemplate(
        stream, pagesize=A4, leftMargin=42, rightMargin=42,
        topMargin=42, bottomMargin=42
    ).build(story)
    return stream.getvalue()


def snapshot_cv(source, profile, user, db):
    # Applications use a separate snapshot, not the student's mutable CV.
    if source == "uploaded":
        original = local_file(profile.cv_file_path)
        return save_pdf(original.read_bytes())
    if source == "generated":
        if not profile.cv_content:
            raise HTTPException(400, "Save your generated CV first.")
        return save_pdf(generate_pdf(CVContent.model_validate(profile.cv_content)))
    raise HTTPException(400, "Select an uploaded or generated CV.")


@router.get("/content")
def get_content(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    content = (
        CVContent.model_validate(profile.cv_content)
        if profile.cv_content else initial_cv(profile, user, db)
    )
    return {
        "content": content.model_dump(mode="json"),
        "is_saved": bool(profile.cv_content),
        "has_uploaded_pdf": bool(profile.cv_file_path)
    }


@router.put("/content")
def save_content(
    data: CVContent, user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    profile.cv_content = data.model_dump(mode="json")
    db.commit()
    return {"message": "CV saved.", "content": profile.cv_content}


@router.post("/preview")
def preview(
    data: CVContent, user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    get_student_profile(user, db)
    return Response(generate_pdf(data), media_type="application/pdf")


@router.get("/pdf")
def download_generated(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    content = CVContent.model_validate(profile.cv_content) if profile.cv_content else initial_cv(profile, user, db)
    return Response(
        generate_pdf(content), media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="CareerPath-CV.pdf"'}
    )


@router.post("/upload", status_code=201)
def upload_pdf(
    file: UploadFile = File(...), user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    try:
        data = file.file.read(MAX_SIZE + 1)
        if len(data) > MAX_SIZE:
            raise HTTPException(413, "Maximum file size is 5 MB.")
        if not (file.filename or "").lower().endswith(".pdf") or not data.startswith(b"%PDF-"):
            raise HTTPException(400, "Only PDF files are accepted.")
        try:
            reader = PdfReader(BytesIO(data))
            if reader.is_encrypted or len(reader.pages) == 0:
                raise ValueError()
        except Exception:
            raise HTTPException(400, "Invalid or encrypted PDF.")
    finally:
        file.file.close()

    old_key = profile.cv_file_path
    new_key = save_pdf(data)
    profile.cv_file_path = new_key
    try:
        db.commit()
    except Exception:
        db.rollback()
        remove_pdf(new_key)
        raise
    remove_pdf(old_key)
    return {"message": "CV uploaded.", "has_uploaded_pdf": True}


@router.get("/uploaded")
def download_uploaded(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    return FileResponse(
        local_file(profile.cv_file_path), media_type="application/pdf",
        filename="uploaded-cv.pdf"
    )


@router.delete("/uploaded")
def delete_uploaded(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile = get_student_profile(user, db)
    old_key = profile.cv_file_path
    profile.cv_file_path = None
    db.commit()
    remove_pdf(old_key)
    return {"message": "Uploaded CV removed."}
