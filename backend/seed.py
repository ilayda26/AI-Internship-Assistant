
from sqlalchemy import select

from database import SessionLocal
from models import Skill


# Initial skills for CareerPath
initial_skills = [
    {"name": "Python", "category": "Programming"},
    {"name": "Java", "category": "Programming"},
    {"name": "JavaScript", "category": "Programming"},
    {"name": "SQL", "category": "Database"},
    {"name": "React", "category": "Frontend"},
    {"name": "Node.js", "category": "Backend"},
    {"name": "Git", "category": "Tools"},
    {"name": "HTML", "category": "Frontend"},
    {"name": "CSS", "category": "Frontend"},
]


def seed_skills():
    db = SessionLocal()

    try:
        added_count = 0

        for skill_data in initial_skills:
            existing_skill = db.scalar(
                select(Skill).where(
                    Skill.name == skill_data["name"]
                )
            )

            if existing_skill is None:
                new_skill = Skill(**skill_data)
                db.add(new_skill)
                added_count += 1

        db.commit()

        print(f"Successfully added {added_count} new skills.")
        print(f"Total initial skills: {len(initial_skills)}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_skills()
