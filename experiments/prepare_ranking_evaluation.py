import pandas as pd
from pathlib import Path

from matching import recommend_collaborators, users, projects


# ==========================================
# 1. EVALUATION CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

OUTPUT_DIR = BASE_DIR / "experiments" / "ranking_evaluation"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

VALIDATION_PROJECTS = ["P001", "P008", "P026"]
TEST_PROJECTS = ["P002", "P023", "P030"]


# ==========================================
# 2. PREPARE EVALUATION DATA
# ==========================================

def prepare_evaluation(project_ids, split_name):

    rows = []

    for project_id in project_ids:

        project = projects[
            projects["project_id"] == project_id
        ].iloc[0]

        candidates = recommend_collaborators(
            project_id,
            top_n=len(users),
            verbose=False,
            mandatory_filters=True
        )

        for _, candidate in candidates.iterrows():

            rows.append({

                "project_id": project_id,
                "project_title": project["title"],
                "project_description": project["description"],
                "required_skills": project["required_skills"],
                "project_category": project["category"],
                "required_role": project["required_role"],
                "required_experience": project["required_experience"],
                "required_hours": project["hours_per_week"],
                "project_collaboration": project["collaboration_mode"],

                "user_id": candidate["user_id"],
                "user_skills": candidate["skills"],
                "user_interests": candidate["interests"],
                "preferred_project_types": candidate["preferred_project_types"],
                "preferred_role": candidate["preferred_role"],
                "user_experience": candidate["experience"],
                "user_availability": candidate["availability"],
                "user_collaboration": candidate["collaboration_mode"],

                "relevance": "",
                "assessment_reason": "",
                "assessor": ""
            })

    evaluation = pd.DataFrame(rows)

    # Shuffle candidates to hide their original ranking.

    evaluation = evaluation.sample(
        frac=1,
        random_state=42
    ).reset_index(drop=True)

    output_file = OUTPUT_DIR / f"{split_name}_assessments.csv"

    # Protect existing AI-assisted assessments.

    if output_file.exists():
        print("File already exists:", output_file)
        return

    evaluation.to_csv(output_file, index=False)

    print(f"\n=== {split_name.upper()} SET ===")
    print("Projects:", len(project_ids))
    print("Candidate assessments:", len(evaluation))
    print("Saved to:", output_file)


# ==========================================
# 3. GENERATE EVALUATION FILES
# ==========================================

if __name__ == "__main__":

    print("\n=== CoFound Ranking Evaluation ===")

    prepare_evaluation(
        VALIDATION_PROJECTS,
        "validation"
    )

    prepare_evaluation(
        TEST_PROJECTS,
        "test"
    )

    print("\nEvaluation datasets prepared.")
    print("Keep assessment provenance with each relevance grade.")