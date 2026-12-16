import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

FILE = (
    BASE_DIR / "experiments" /
    "ranking_evaluation" / "validation_assessments.csv"
)

assessments = {

    # FitTrack
    ("P001", "U086"): (1, "Good technical fit but missing UI/UX."),
    ("P001", "U002"): (1, "Missing UI/UX and prefers hybrid work."),
    ("P001", "U142"): (2, "Complete skills, correct role and remote compatibility."),
    ("P001", "U093"): (1, "Relevant fitness interests but missing React Native."),
    ("P001", "U156"): (2, "Complete skills and relevant health technology interests; hybrid preference requires agreement."),
    ("P001", "U128"): (2, "Complete skills and strong technical background; hybrid preference requires agreement."),
    ("P001", "U177"): (1, "Relevant interests but missing React Native."),
    ("P001", "U170"): (1, "Relevant skills but prefers on-site work."),
    ("P001", "U100"): (1, "Good technical fit but missing UI/UX."),
    ("P001", "U044"): (1, "Missing React Native and prefers hybrid work."),
    ("P001", "U024"): (1, "Relevant mobile development skills but missing UI/UX."),

    # DesignHub
    ("P008", "U052"): (1, "Relevant design experience but missing prototyping."),
    ("P008", "U157"): (2, "Complete skills, correct role and strong design interests."),
    ("P008", "U135"): (0, "Different preferred role and limited design alignment."),
    ("P008", "U093"): (0, "Mobile development focus and limited design alignment."),
    ("P008", "U001"): (1, "Strong design interests but missing prototyping."),
    ("P008", "U185"): (1, "Correct role and remote preference but incomplete skills."),
    ("P008", "U128"): (0, "Different preferred role and collaboration preference."),
    ("P008", "U030"): (1, "Strong design background but missing prototyping."),

    # ChatAssist
    ("P026", "U104"): (2, "Complete skills and correct role; remote preference requires agreement."),
    ("P026", "U090"): (1, "Missing PyTorch and prefers on-site work."),
    ("P026", "U125"): (2, "Complete skills and advanced experience; remote preference requires agreement."),
    ("P026", "U174"): (1, "Correct role and collaboration mode but missing NLP."),
    ("P026", "U160"): (1, "Strong AI interests but missing NLP."),
    ("P026", "U097"): (1, "Missing NLP and prefers remote work."),
    ("P026", "U008"): (1, "Relevant AI interests but missing NLP and prefers on-site work."),
    ("P026", "U076"): (2, "Complete skills, correct role and matching collaboration mode.")
}

df = pd.read_csv(FILE, keep_default_na=False)

# Protect existing assessments.
if df["relevance"].astype(str).str.strip().ne("").any():
    raise ValueError("Existing assessments found. File was not overwritten.")

# Verify that all candidate pairs match.
pairs = list(zip(df["project_id"], df["user_id"]))

if len(pairs) != len(assessments) or set(pairs) != set(assessments):
    raise ValueError("Candidate pairs do not match the assessments.")

# Save assessments.
for index, row in df.iterrows():

    key = (row["project_id"], row["user_id"])
    relevance, reason = assessments[key]

    df.at[index, "relevance"] = str(relevance)
    df.at[index, "assessment_reason"] = reason
    df.at[index, "assessor"] = "AI-assisted (ChatGPT)"

df.to_csv(FILE, index=False)

print("\n=== Validation Assessments Saved ===")
print("Total assessments:", len(df))

print("\nRelevance distribution:")
print(df["relevance"].value_counts().sort_index())

print("Saved to:", FILE)