import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from skill_normalization import normalize_skills, normalized_skill_match


# ==========================================
# 1. LOAD THE DEFAULT DATASETS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

users = pd.read_csv(BASE_DIR / "data" / "user_profiles.csv")
projects = pd.read_csv(BASE_DIR / "data" / "projects.csv")

print("=== CoFound AI Collaborator Matching ===")

print("\n=== Dataset Summary ===")
print("Total users:", len(users))
print("Total projects:", len(projects))


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def split_items(value):
    """Convert comma-separated text into a set of lowercase values."""

    if pd.isna(value):
        return set()

    return {
        item.strip().lower()
        for item in str(value).split(",")
        if item.strip()
    }


def normalize_text(value):
    """Normalize text for simple category and role comparisons."""

    if pd.isna(value):
        return ""

    return str(value).strip().lower()


# ==========================================
# 3. SKILL MATCHING
# ==========================================

def calculate_skill_match(user_skills, required_skills):
    """
    Calculate skill coverage using normalized skill names
    and recognized skill aliases.
    """

    return normalized_skill_match(
        user_skills,
        required_skills
    )

# ==========================================
# 4. INTEREST MATCHING
# ==========================================

def calculate_interest_match(
    user_interests,
    preferred_project_types,
    project_category
):
    """
    Compare the project category with the user's
    interests and preferred project types.

    This is an exact category matching method.
    """

    interests = split_items(user_interests)
    preferred_types = split_items(preferred_project_types)
    categories = split_items(project_category)

    if not categories:
        return 0.0

    combined_preferences = interests.union(preferred_types)

    matching_categories = combined_preferences.intersection(categories)

    return len(matching_categories) / len(categories)


# ==========================================
# 5. AVAILABILITY MATCHING
# ==========================================

def calculate_availability_match(hours_available, hours_required):
    """
    Compare user availability with the project's
    required weekly commitment.

    Full score = enough available hours.
    Partial score = insufficient available hours.
    """

    try:

        available = float(hours_available)
        required = float(hours_required)

        if required <= 0:
            return 0.0

        return max(0.0, min(available / required, 1.0))

    except (ValueError, TypeError):
        return 0.0


# ==========================================
# 6. ROLE MATCHING
# ==========================================

def calculate_role_match(preferred_role, required_role):
    """
    Return 1 if the candidate's preferred role
    matches the project's required role.
    """

    user_role = normalize_text(preferred_role)
    project_role = normalize_text(required_role)

    if not user_role or not project_role:
        return 0.0

    return 1.0 if user_role == project_role else 0.0


# ==========================================
# 7. EXPERIENCE MATCHING
# ==========================================

def calculate_experience_match(user_experience, required_experience):
    """
    Check whether the candidate meets the
    project's minimum experience requirement.
    """

    levels = {
        "beginner": 1,
        "intermediate": 2,
        "advanced": 3
    }

    user_level = levels.get(normalize_text(user_experience), 0)
    required_level = levels.get(normalize_text(required_experience), 0)

    if user_level == 0 or required_level == 0:
        return 0.0

    return 1.0 if user_level >= required_level else 0.0


# ==========================================
# 8. COLLABORATION MODE MATCHING
# ==========================================

def calculate_collaboration_match(user_mode, project_mode):
    """
    Compare preferred collaboration modes.

    Exact match = 1.0
    Hybrid/On-site combination = 0.5
    Otherwise = 0.0

    These are prototype assumptions.
    """

    user_mode = normalize_text(user_mode)
    project_mode = normalize_text(project_mode)

    if not user_mode or not project_mode:
        return 0.0

    if user_mode == project_mode:
        return 1.0

    if {user_mode, project_mode} == {"hybrid", "on-site"}:
        return 0.5

    return 0.0


# ==========================================
# 9. RECOMMEND COLLABORATORS
# ==========================================

def recommend_collaborators(
    project_id,
    top_n=3,
    verbose=True,
    mandatory_filters=True,
    user_data=None,
    project_data=None
):
    """
    Recommend the top candidates for a project
    using content-based matching and weighted ranking.

    mandatory_filters=True:
        Skill-focused AI with mandatory requirements.

    mandatory_filters=False:
        Skill-focused AI without mandatory filters for comparison.

    user_data:
        Optional DataFrame containing user profiles.

    project_data:
        Optional DataFrame containing projects.

    If no DataFrames are provided, the original
    CSV datasets are used for compatibility with
    existing experiments.
    """

    # Use the provided SQLite data when available.
    # Otherwise, use the default CSV datasets.

    active_users = (
        users if user_data is None else user_data
    )

    active_projects = (
        projects if project_data is None else project_data
    )

    if active_projects.empty:
        return pd.DataFrame()

    selected = active_projects[
        active_projects["project_id"] == project_id
    ]

    if selected.empty:
        if verbose:
            print("Project not found:", project_id)
        return pd.DataFrame()

    # Handle an empty community safely.

    if active_users.empty:
        if verbose:
            print("No collaborator profiles available.")
        return pd.DataFrame()

    project = selected.iloc[0]

    if verbose:
        print("\n===================================")
        print("Project:", project["title"])
        print("Description:", project["description"])
        print("Required Skills:", project["required_skills"])
        print("Required Role:", project["required_role"])
        print("Required Experience:", project["required_experience"])
        print("Hours per Week:", project["hours_per_week"])
        print("Collaboration Mode:", project["collaboration_mode"])
        print("Category:", project["category"])
        print("===================================")

        # ======================================
    # 10. PREPARE TEXT FOR TF-IDF
    # ======================================

    project_text = " ".join([
        normalize_text(project["description"]),
        " ".join(sorted(
            normalize_skills(project["required_skills"])
        )),
        normalize_text(project["category"])
    ])

    user_texts = active_users.apply(
        lambda user: " ".join([
            " ".join(sorted(
                normalize_skills(user["skills"])
            )),
            normalize_text(user["interests"]),
            normalize_text(user["preferred_project_types"])
        ]),
        axis=1
    ).tolist()

    all_texts = [project_text] + user_texts

       # ======================================
    # 11. TF-IDF VECTORIZATION
    # ======================================

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    try:

        tfidf_matrix = vectorizer.fit_transform(all_texts)

        # ======================================
        # 12. COSINE SIMILARITY
        # ======================================

        similarity_scores = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:]
        ).flatten()

    except ValueError as error:

        if "empty vocabulary" not in str(error).lower():
            raise

        similarity_scores = [0.0] * len(active_users)

    # ======================================
    # 13. CALCULATE MATCHING SCORES
    # ======================================

    results = active_users.copy()

    results["text_similarity"] = similarity_scores

    results["skill_match"] = results["skills"].apply(
        lambda skills: calculate_skill_match(
            skills,
            project["required_skills"]
        )
    )

    results["interest_match"] = results.apply(
        lambda user: calculate_interest_match(
            user["interests"],
            user["preferred_project_types"],
            project["category"]
        ),
        axis=1
    )

    results["availability_match"] = results["availability"].apply(
        lambda hours: calculate_availability_match(
            hours,
            project["hours_per_week"]
        )
    )

    results["role_match"] = results["preferred_role"].apply(
        lambda role: calculate_role_match(
            role,
            project["required_role"]
        )
    )

    results["experience_match"] = results["experience"].apply(
        lambda experience: calculate_experience_match(
            experience,
            project["required_experience"]
        )
    )

    results["collaboration_match"] = results["collaboration_mode"].apply(
        lambda mode: calculate_collaboration_match(
            mode,
            project["collaboration_mode"]
        )
    )

    # ======================================
    # 14. WEIGHTED MATCHING FORMULA
    # ======================================

    # Skill-focused AI selected on validation. Hours and experience
    # remain mandatory gates and contribute no ranking points.
    results["final_score"] = (
        0.20 * results["text_similarity"] +
        0.50 * results["skill_match"] +
        0.10 * results["interest_match"] +
        0.15 * results["role_match"] +
        0.05 * results["collaboration_match"]
    ).clip(0, 1)

    # Convert the weighted score to a 0-100 scale.
    # This is not a probability of success.

    results["match_score"] = (
        results["final_score"] * 100
    ).round(2)

    # ======================================
    # 15. FILTER AND RANK CANDIDATES
    # ======================================

    if mandatory_filters:

        # Mandatory filter 1: Required skills
        # A candidate must possess at least two required skills.
        # If the project requires only one skill, one is sufficient.

        required_skills = normalize_skills(project["required_skills"])

        minimum_skills = min(2, len(required_skills))

        results["matched_skill_count"] = results["skills"].apply(
        lambda skills: len(normalize_skills(skills) & required_skills)
        )

        # Mandatory filter 2: Experience
        # The candidate must meet or exceed the required level.

        # Mandatory filter 3: Availability
        # The candidate must have enough available hours per week.

        available = pd.to_numeric(
            results["availability"],
            errors="coerce"
        )

        required_hours = pd.to_numeric(
            project["hours_per_week"],
            errors="coerce"
        )

        # Reject projects with invalid mandatory requirements.

        if (
            not required_skills
            or pd.isna(required_hours)
            or required_hours <= 0
        ):
            results = results.iloc[0:0].copy()

        else:

            # Apply all three mandatory filters.
            # A candidate must satisfy every condition.

            results = results[
                (results["matched_skill_count"] >= minimum_skills) &
                (results["experience_match"] == 1.0) &
                (available >= required_hours)
            ].copy()

        if verbose:
            print(
                "Eligible candidates:",
                len(results),
                "/",
                len(active_users)
            )

    else:

        # Skill-focused AI without mandatory filters, retained for controlled comparison.
        # Candidates need matching skills or positive text similarity.

        results = results[
            (results["skill_match"] > 0) |
            (results["text_similarity"] > 0)
        ].copy()

    # Sort by final score.
    # User ID provides deterministic tie-breaking.

    results = results.sort_values(
        by=["final_score", "user_id"],
        ascending=[False, True]
    )

    # Return up to three eligible candidates.
    # If fewer candidates qualify, return only those candidates.

    top_results = results.head(top_n).copy()

    # ======================================
    # 16. DISPLAY RECOMMENDATIONS
    # ======================================

    if verbose:
        print("\n=== Top Collaborator Recommendations ===")

        if top_results.empty:
            print("No suitable collaborators found.")

        else:
            for rank, (_, user) in enumerate(
                top_results.iterrows(),
                start=1
            ):
                print(f"\n{rank}. {user['name']}")
                print("   User ID:", user["user_id"])
                print("   Skills:", user["skills"])
                print("   Preferred Role:", user["preferred_role"])
                print("   Experience:", user["experience"])

                print(
                    "   Availability:",
                    user["availability"],
                    "hours/week"
                )

                print(
                    "   Text Similarity:",
                    round(user["text_similarity"], 4)
                )

                print(
                    "   Skill Match:",
                    round(user["skill_match"] * 100, 2),
                    "%"
                )

                print(
                    "   Interest Match:",
                    round(user["interest_match"] * 100, 2),
                    "%"
                )

                print(
                    "   Availability Match:",
                    round(user["availability_match"] * 100, 2),
                    "%"
                )

                print(
                    "   Role Match:",
                    round(user["role_match"] * 100, 2),
                    "%"
                )

                print(
                    "   Experience Match:",
                    round(user["experience_match"] * 100, 2),
                    "%"
                )

                print(
                    "   Collaboration Match:",
                    round(user["collaboration_match"] * 100, 2),
                    "%"
                )

                print(
                    "   Final Match Score:",
                    user["match_score"],
                    "/ 100"
                )

    return top_results


# ==========================================
# 17. RUN RECOMMENDATIONS FOR ALL PROJECTS
# ==========================================

if __name__ == "__main__":

    for _, project in projects.iterrows():

        print(
            f"\n\n########## "
            f"{project['title'].upper()} "
            f"##########"
        )

        recommend_collaborators(project["project_id"])