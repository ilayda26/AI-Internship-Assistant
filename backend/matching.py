from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def text_similarity(profile_text, job_text):
    if not profile_text.strip() or not job_text.strip():
        return 0.0
    try:
        vectors = TfidfVectorizer(
            ngram_range=(1, 2), sublinear_tf=True
        ).fit_transform([profile_text, job_text])
    except ValueError:
        return 0.0
    return float(cosine_similarity(vectors[0], vectors[1])[0, 0])


def calculate_match(requirements, candidate_skills, profile_text, job_text):
    evidence_map = []
    total_weight = earned = 0
    groups = {"required": [0, 0], "preferred": [0, 0]}

    for requirement in requirements:
        skill_id = requirement["skill_id"]
        group = "required" if requirement["is_required"] else "preferred"
        weight = requirement["importance"] * (2 if group == "required" else 1)
        candidate = candidate_skills.get(skill_id)

        if candidate is None:
            state = "missing_information"
            credit = 0
            suggestion = f"Check whether you have experience with {requirement['name']}."
            evidence = []
        else:
            evidence = candidate.get("evidence", [])
            state = "evidence_supported" if evidence else "self_reported"
            if candidate.get("hypothetical"):
                state = "hypothetical"
            credit = 1.0 if evidence else 0.7
            suggestion = None if evidence else (
                f"Add a relevant project or example demonstrating {requirement['name']}."
            )

        total_weight += weight
        earned += weight * credit
        groups[group][0] += weight * credit
        groups[group][1] += weight

        evidence_map.append({
            **requirement,
            "status": state,
            "evidence": evidence,
            "suggestion": suggestion
        })

    # Explicit requirements remain the primary signal; NLP adds text relevance.
    structured = earned / total_weight if total_weight else 0.0
    text_score = text_similarity(profile_text, job_text)
    score = round(100 * (0.85 * structured + 0.15 * text_score), 1)

    required_missing = any(
        item["is_required"] and item["status"] == "missing_information"
        for item in evidence_map
    )

    if score >= 70 and not required_missing:
        level = "Apply Now"
    elif score >= 40:
        level = "Stretch"
    else:
        level = "Not Yet"

    coverage = {
        key: round(100 * values[0] / values[1], 1) if values[1] else None
        for key, values in groups.items()
    }
    matched = [x["name"] for x in evidence_map if x["status"] in (
        "evidence_supported", "self_reported", "hypothetical"
    )]
    missing = [x["name"] for x in evidence_map if x["status"] == "missing_information"]

    return {
        "score": score,
        "level": level,
        "structured_score": round(structured * 100, 1),
        "text_similarity": round(text_score * 100, 1),
        "required_coverage": coverage["required"],
        "preferred_coverage": coverage["preferred"],
        "matched_skills": matched,
        "missing_information": missing,
        "evidence_map": evidence_map,
        "explanation": (
            f"Profile includes: {', '.join(matched) or 'no listed matching skills'}. "
            f"Missing profile information: {', '.join(missing) or 'none for listed skills'}."
        ),
        "disclaimer": "Profile alignment only; not a hiring probability or eligibility decision."
    }
