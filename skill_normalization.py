import pandas as pd
import re


# ==========================================
# 1. SKILL ALIASES
# ==========================================

SKILL_ALIASES = {
    "js": "javascript",
    "ts": "typescript",
    "react.js": "react",
    "reactjs": "react",
    "nodejs": "node.js",
    "node js": "node.js",
    "vue.js": "vue",
    "vuejs": "vue",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "k8s": "kubernetes",
    "postgres": "postgresql",
    "tf": "tensorflow",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "ui ux": "ui/ux",
    "ui-ux": "ui/ux",
    "ux/ui": "ui/ux",
    "powerbi": "power bi",
    "ci cd": "ci/cd",
    "ci-cd": "ci/cd"
}


# ==========================================
# 2. NORMALIZE INDIVIDUAL SKILLS
# ==========================================

def normalize_skill(value):

    if pd.isna(value):
        return ""

    skill = str(value).strip().lower()
    skill = re.sub(r"\s+", " ", skill)

    return SKILL_ALIASES.get(skill, skill)


# ==========================================
# 3. NORMALIZE SKILL LISTS
# ==========================================

def normalize_skills(value):

    if pd.isna(value):
        return set()

    return {
        normalize_skill(skill)
        for skill in str(value).split(",")
        if skill.strip()
    }


# ==========================================
# 4. NORMALIZED SKILL MATCHING
# ==========================================

def normalized_skill_match(user_skills, required_skills):

    user_set = normalize_skills(user_skills)
    required_set = normalize_skills(required_skills)

    if not required_set:
        return 0.0

    matching_skills = user_set.intersection(required_set)

    return len(matching_skills) / len(required_set)