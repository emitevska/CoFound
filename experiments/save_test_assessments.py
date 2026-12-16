import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

FILE_PATH = (
    BASE_DIR
    / "experiments"
    / "ranking_evaluation"
    / "test_assessments.csv"
)


# ==========================================
# 1. RELEVANCE ASSESSMENTS
# ==========================================

assessments = {

    # SmartStudy

    ("P002", "U200"): (
        0, "Different preferred role and missing Flask."
    ),

    ("P002", "U111"): (
        2, "Complete skills, relevant interests, correct role and collaboration mode."
    ),

    ("P002", "U120"): (
        0, "Missing Machine Learning and prefers backend development."
    ),

    ("P002", "U003"): (
        2, "Complete skills, relevant interests and remote compatibility."
    ),

    ("P002", "U172"): (
        0, "Different preferred role and missing Flask."
    ),

    ("P002", "U010"): (
        2, "Complete skills and strong AI interests; hybrid preference requires agreement."
    ),

    ("P002", "U139"): (
        1, "Complete skills but prefers on-site collaboration."
    ),

    ("P002", "U083"): (
        1, "Relevant AI background but missing Flask."
    ),

    ("P002", "U102"): (
        0, "Different preferred role, missing Flask and prefers on-site work."
    ),

    ("P002", "U155"): (
        0, "Missing Machine Learning, different role and collaboration preference."
    ),

    ("P002", "U085"): (
        0, "Backend development focus and missing Machine Learning."
    ),


    # HabitHero

    ("P023", "U025"): (
        1, "Correct role but missing Firebase."
    ),

    ("P023", "U072"): (
        1, "Complete skills and relevant interests but prefers remote work."
    ),

    ("P023", "U093"): (
        1, "Strong technical background and relevant interests but prefers remote work."
    ),

    ("P023", "U177"): (
        2, "Complete skills, relevant interests and compatible hybrid preference."
    ),

    ("P023", "U135"): (
        1, "Missing Firebase and prefers remote work."
    ),

    ("P023", "U044"): (
        2, "Complete skills, correct role and compatible hybrid preference."
    ),


    # CityExplorer

    ("P030", "U086"): (
        2, "Complete skills and correct role; remote preference requires agreement."
    ),

    ("P030", "U024"): (
        2, "Complete skills and relevant mobile development background; remote preference requires agreement."
    ),

    ("P030", "U170"): (
        2, "Complete skills, correct role and compatible on-site preference."
    ),

    ("P030", "U002"): (
        2, "Complete skills, correct role and matching collaboration mode."
    ),

    ("P030", "U100"): (
        2, "Complete skills and correct role; remote preference requires agreement."
    ),

    ("P030", "U128"): (
        1, "Strong travel interests but missing explicit JavaScript skill."
    ),

    ("P030", "U142"): (
        1, "Relevant travel interests but missing explicit JavaScript skill."
    ),

    ("P030", "U156"): (
        1, "Relevant travel interests and matching collaboration mode but missing explicit JavaScript skill."
    )
}


# ==========================================
# 2. LOAD TEST DATASET
# ==========================================

df = pd.read_csv(
    FILE_PATH,
    keep_default_na=False,
    dtype=str
)

if df["relevance"].str.strip().ne("").any():
    raise ValueError(
        "Existing assessments found. File was not overwritten."
    )

if df.duplicated(["project_id", "user_id"]).any():
    raise ValueError("Duplicate candidate pairs found.")

dataset_pairs = set(zip(
    df["project_id"],
    df["user_id"]
))

if dataset_pairs != set(assessments.keys()):
    raise ValueError(
        "Assessment pairs do not match the test dataset."
    )


# ==========================================
# 3. SAVE ASSESSMENTS
# ==========================================

for index, row in df.iterrows():

    key = (
        row["project_id"],
        row["user_id"]
    )

    relevance, reason = assessments[key]

    df.at[index, "relevance"] = str(relevance)
    df.at[index, "assessment_reason"] = reason
    df.at[index, "assessor"] = "AI-assisted (ChatGPT)"


df.to_csv(FILE_PATH, index=False)


# ==========================================
# 4. DISPLAY SUMMARY
# ==========================================

print("\n=== Test Assessments Saved ===")

print("Total assessments:", len(df))

print(
    "Missing labels:",
    df["relevance"].str.strip().eq("").sum()
)

print("\nRelevance distribution:")

print(
    df["relevance"]
    .value_counts()
    .sort_index()
)

print("\nTest assessments successfully saved.")