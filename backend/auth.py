
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import (
    User,
    StudentProfile,
    Skill,
    StudentSkill,
    SkillEvidence
)
from schemas import (
    UserRegister,
    UserLogin,
    Token,
    UserResponse,
    StudentProfileUpdate,
    StudentSkillCreate,
    SkillEvidenceCreate,
    StudentSkillUpdate
)

from security import hash_password, verify_password, create_access_token
from jose import JWTError, jwt
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Security
from security import SECRET_KEY, ALGORITHM


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


bearer_scheme = HTTPBearer()


# =========================
# STUDENT REGISTRATION
# =========================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_student(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    email = str(user_data.email).lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This email is already registered."
        )

    try:
        new_user = User(
            email=email,
            password_hash=hash_password(user_data.password),
            role="student"
        )

        db.add(new_user)
        db.flush()

        new_profile = StudentProfile(
            user_id=new_user.id,
            full_name=user_data.full_name
        )

        db.add(new_profile)
        db.commit()
        db.refresh(new_user)

        return new_user

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This email is already registered."
        )


# =========================
# USER LOGIN
# =========================

@router.post("/login", response_model=Token)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    email = str(user_data.email).lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user or not verify_password(
        user_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# =========================
# GET CURRENT USER
# =========================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token."
            )

    except (JWTError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token."
        )

    user = db.get(User, int(user_id))

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found."
        )

    return user


# =========================
# GET MY PROFILE
# =========================

@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.scalar(
        select(StudentProfile).where(
            StudentProfile.user_id == current_user.id
        )
    )

    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
        "profile": {
            "full_name": profile.full_name,
            "university": profile.university,
            "degree_program": profile.degree_program,
            "graduation_year": profile.graduation_year
        } if profile else None
    }


# =========================
# UPDATE STUDENT PROFILE
# =========================

@router.patch("/me")
def update_my_profile(
    profile_data: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.scalar(
        select(StudentProfile).where(
            StudentProfile.user_id == current_user.id
        )
    )

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    update_data = profile_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No profile information provided."
        )

    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return {
        "message": "Profile updated successfully!",
        "profile": {
            "full_name": profile.full_name,
            "university": profile.university,
            "degree_program": profile.degree_program,
            "graduation_year": profile.graduation_year,
            "bio": profile.bio,
            "allow_company_view": profile.allow_company_view
        }
    }


# =========================
# GET AVAILABLE SKILLS
# =========================

@router.get("/skills")
def get_available_skills(
    db: Session = Depends(get_db)
):
    skills = db.scalars(
        select(Skill).order_by(Skill.name)
    ).all()

    return [
        {
            "id": skill.id,
            "name": skill.name,
            "category": skill.category
        }
        for skill in skills
    ]


# =========================
# ADD SKILL TO STUDENT PROFILE
# =========================

from fastapi import APIRouter, Depends, HTTPException, status, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from jose import JWTError, jwt

from database import get_db

from models import (
    User,
    StudentProfile,
    Skill,
    StudentSkill,
    SkillEvidence
)

from schemas import (
    UserRegister,
    UserLogin,
    Token,
    UserResponse,
    StudentProfileUpdate,
    StudentSkillCreate,
    SkillEvidenceCreate,
    StudentSkillUpdate
)

from security import (
    hash_password,
    verify_password,
    create_access_token,
    SECRET_KEY,
    ALGORITHM
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

bearer_scheme = HTTPBearer()


# =========================
# STUDENT REGISTRATION
# =========================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_student(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    email = str(user_data.email).lower()

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="This email is already registered."
        )

    try:
        new_user = User(
            email=email,
            password_hash=hash_password(user_data.password),
            role="student"
        )

        db.add(new_user)
        db.flush()

        new_profile = StudentProfile(
            user_id=new_user.id,
            full_name=user_data.full_name
        )

        db.add(new_profile)
        db.commit()
        db.refresh(new_user)

        return new_user

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="This email is already registered."
        )


# =========================
# USER LOGIN
# =========================

@router.post("/login", response_model=Token)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    email = str(user_data.email).lower()

    user = db.scalar(
        select(User).where(User.email == email)
    )

    if not user or not verify_password(
        user_data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password."
        )

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role
        }
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# =========================
# GET CURRENT USER
# =========================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found."
        )

    return user


# =========================
# HELPER FUNCTIONS
# =========================

def get_student_profile(
    current_user: User,
    db: Session
):
    if current_user.role != "student":
        raise HTTPException(
            status_code=403,
            detail="Student access required."
        )

    profile = db.scalar(
        select(StudentProfile).where(
            StudentProfile.user_id == current_user.id
        )
    )

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Student profile not found."
        )

    return profile


def get_student_skill(
    student_id: int,
    skill_id: int,
    db: Session
):
    student_skill = db.scalar(
        select(StudentSkill).where(
            StudentSkill.student_id == student_id,
            StudentSkill.skill_id == skill_id
        )
    )

    if student_skill is None:
        raise HTTPException(
            status_code=404,
            detail="Skill not found in your profile."
        )

    return student_skill


def format_evidence(evidence: SkillEvidence):
    return {
        "id": evidence.id,
        "evidence_type": evidence.evidence_type,
        "title": evidence.title,
        "description": evidence.description,
        "evidence_url": evidence.evidence_url
    }


def format_profile(profile: StudentProfile):
    return {
        "full_name": profile.full_name,
        "university": profile.university,
        "degree_program": profile.degree_program,
        "graduation_year": profile.graduation_year,
        "bio": profile.bio,
        "allow_company_view": profile.allow_company_view
    }


# =========================
# GET MY PROFILE
# =========================

@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.scalar(
        select(StudentProfile).where(
            StudentProfile.user_id == current_user.id
        )
    )

    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "role": current_user.role,
        "profile": format_profile(profile) if profile else None
    }


# =========================
# UPDATE STUDENT PROFILE
# =========================

@router.patch("/me")
def update_my_profile(
    profile_data: StudentProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    update_data = profile_data.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No profile information provided."
        )

    if (
        "full_name" in update_data
        and not update_data["full_name"]
    ):
        raise HTTPException(
            status_code=400,
            detail="Full name cannot be empty."
        )

    if (
        "allow_company_view" in update_data
        and update_data["allow_company_view"] is None
    ):
        raise HTTPException(
            status_code=400,
            detail="Company visibility must be true or false."
        )

    for field, value in update_data.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return {
        "message": "Profile updated successfully!",
        "profile": format_profile(profile)
    }


# =========================
# GET AVAILABLE SKILLS
# =========================

@router.get("/skills")
def get_available_skills(
    db: Session = Depends(get_db)
):
    skills = db.scalars(
        select(Skill).order_by(Skill.name)
    ).all()

    return [
        {
            "id": skill.id,
            "name": skill.name,
            "category": skill.category
        }
        for skill in skills
    ]


# =========================
# ADD STUDENT SKILL
# =========================

@router.post("/me/skills", status_code=201)
def add_student_skill(
    skill_data: StudentSkillCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    skill = db.get(Skill, skill_data.skill_id)

    if skill is None:
        raise HTTPException(
            status_code=404,
            detail="Skill not found."
        )

    existing_skill = db.scalar(
        select(StudentSkill).where(
            StudentSkill.student_id == profile.id,
            StudentSkill.skill_id == skill.id
        )
    )

    if existing_skill:
        raise HTTPException(
            status_code=409,
            detail="This skill has already been added."
        )

    new_student_skill = StudentSkill(
        student_id=profile.id,
        skill_id=skill.id,
        proficiency_level=skill_data.proficiency_level,
        is_self_reported=True
    )

    try:
        db.add(new_student_skill)
        db.commit()
        db.refresh(new_student_skill)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="This skill could not be added."
        )

    return {
        "message": "Skill added successfully!",
        "skill": {
            "id": skill.id,
            "name": skill.name,
            "category": skill.category,
            "proficiency_level": new_student_skill.proficiency_level
        }
    }


# =========================
# GET MY SKILLS
# =========================

@router.get("/me/skills")
def get_my_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    results = db.execute(
        select(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .where(StudentSkill.student_id == profile.id)
        .order_by(Skill.name)
    ).all()

    return {
        "total": len(results),
        "skills": [
            {
                "id": student_skill.id,
                "skill_id": skill.id,
                "name": skill.name,
                "category": skill.category,
                "proficiency_level": student_skill.proficiency_level,
                "is_self_reported": student_skill.is_self_reported
            }
            for student_skill, skill in results
        ]
    }


# =========================
# UPDATE STUDENT SKILL
# =========================

@router.patch("/me/skills/{skill_id}")
def update_student_skill(
    skill_id: int,
    skill_data: StudentSkillUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    student_skill = get_student_skill(
        profile.id,
        skill_id,
        db
    )

    student_skill.proficiency_level = (
        skill_data.proficiency_level
    )

    db.commit()
    db.refresh(student_skill)

    return {
        "message": "Skill updated successfully.",
        "skill_id": student_skill.skill_id,
        "proficiency_level": student_skill.proficiency_level
    }


# =========================
# REMOVE STUDENT SKILL
# =========================

@router.delete("/me/skills/{skill_id}")
def remove_student_skill(
    skill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    student_skill = get_student_skill(
        profile.id,
        skill_id,
        db
    )

    evidence_list = db.scalars(
        select(SkillEvidence).where(
            SkillEvidence.student_skill_id == student_skill.id
        )
    ).all()

    for evidence in evidence_list:
        db.delete(evidence)

    db.flush()

    db.delete(student_skill)
    db.commit()

    return {
        "message": "Skill removed successfully."
    }


# =========================
# ADD SKILL EVIDENCE
# =========================

@router.post(
    "/me/skills/{skill_id}/evidence",
    status_code=201
)
def add_skill_evidence(
    skill_id: int,
    evidence_data: SkillEvidenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    student_skill = get_student_skill(
        profile.id,
        skill_id,
        db
    )

    evidence = SkillEvidence(
        student_skill_id=student_skill.id,
        evidence_type=evidence_data.evidence_type,
        title=evidence_data.title,
        description=evidence_data.description,
        evidence_url=(
            str(evidence_data.evidence_url)
            if evidence_data.evidence_url
            else None
        )
    )

    db.add(evidence)
    db.commit()
    db.refresh(evidence)

    return {
        "message": "Skill evidence added successfully!",
        "evidence": format_evidence(evidence)
    }


# =========================
# GET SKILL EVIDENCE
# =========================

@router.get("/me/skills/{skill_id}/evidence")
def get_skill_evidence(
    skill_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    student_skill = get_student_skill(
        profile.id,
        skill_id,
        db
    )

    evidence_list = db.scalars(
        select(SkillEvidence).where(
            SkillEvidence.student_skill_id == student_skill.id
        ).order_by(SkillEvidence.id)
    ).all()

    return {
        "skill_id": skill_id,
        "total": len(evidence_list),
        "evidence": [
            format_evidence(item)
            for item in evidence_list
        ]
    }


# =========================
# DELETE SKILL EVIDENCE
# =========================

@router.delete(
    "/me/skills/{skill_id}/evidence/{evidence_id}"
)
def delete_skill_evidence(
    skill_id: int,
    evidence_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    student_skill = get_student_skill(
        profile.id,
        skill_id,
        db
    )

    evidence = db.scalar(
        select(SkillEvidence).where(
            SkillEvidence.id == evidence_id,
            SkillEvidence.student_skill_id == student_skill.id
        )
    )

    if evidence is None:
        raise HTTPException(
            status_code=404,
            detail="Skill evidence not found."
        )

    db.delete(evidence)
    db.commit()

    return {
        "message": "Skill evidence removed successfully."
    }


# =========================
# SKILL EVIDENCE MAP
# =========================

@router.get("/me/skill-evidence-map")
def get_skill_evidence_map(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = get_student_profile(current_user, db)

    results = db.execute(
        select(StudentSkill, Skill)
        .join(Skill, StudentSkill.skill_id == Skill.id)
        .where(StudentSkill.student_id == profile.id)
        .order_by(Skill.name)
    ).all()

    evidence_list = db.scalars(
        select(SkillEvidence)
        .join(
            StudentSkill,
            SkillEvidence.student_skill_id == StudentSkill.id
        )
        .where(StudentSkill.student_id == profile.id)
        .order_by(SkillEvidence.id)
    ).all()

    evidence_by_skill = {}

    for evidence in evidence_list:
        evidence_by_skill.setdefault(
            evidence.student_skill_id,
            []
        ).append(format_evidence(evidence))

    skill_map = []
    supported_count = 0
    self_reported_count = 0

    for student_skill, skill in results:

        evidence = evidence_by_skill.get(
            student_skill.id,
            []
        )

        if evidence:
            evidence_status = "Evidence supported"
            supported_count += 1
        else:
            evidence_status = "Self-reported"
            self_reported_count += 1

        skill_map.append({
            "skill_id": skill.id,
            "name": skill.name,
            "category": skill.category,
            "proficiency_level": student_skill.proficiency_level,
            "status": evidence_status,
            "evidence_count": len(evidence),
            "evidence": evidence
        })

    total_skills = len(skill_map)

    evidence_coverage = (
        round((supported_count / total_skills) * 100, 2)
        if total_skills > 0
        else 0
    )

    return {
        "total_skills": total_skills,
        "skills_with_evidence": supported_count,
        "self_reported_skills": self_reported_count,
        "evidence_coverage": evidence_coverage,
        "skills": skill_map
    }