import math
import pandas as pd
import argparse
from pathlib import Path

from matching import recommend_collaborators, users
from baseline import filtered_baseline_recommendations


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "experiments" / "ranking_evaluation"

K = 3

parser = argparse.ArgumentParser()

parser.add_argument(
    "--split",
    choices=["validation", "test"],
    default="validation"
)

args = parser.parse_args()

SPLIT = args.split

SELECTED_METHOD = "Skill-focused AI"

WEIGHT_CONFIGURATIONS = {

    "Current AI": {
        "text_similarity": 0.30,
        "skill_match": 0.25,
        "interest_match": 0.10,
        "availability_match": 0.10,
        "role_match": 0.10,
        "experience_match": 0.10,
        "collaboration_match": 0.05
    },

    "Balanced AI": {
        "text_similarity": 0.30,
        "skill_match": 0.40,
        "interest_match": 0.10,
        "availability_match": 0.00,
        "role_match": 0.15,
        "experience_match": 0.00,
        "collaboration_match": 0.05
    },

    "Skill-focused AI": {
        "text_similarity": 0.20,
        "skill_match": 0.50,
        "interest_match": 0.10,
        "availability_match": 0.00,
        "role_match": 0.15,
        "experience_match": 0.00,
        "collaboration_match": 0.05
    },

    "Text-focused AI": {
        "text_similarity": 0.45,
        "skill_match": 0.25,
        "interest_match": 0.10,
        "availability_match": 0.00,
        "role_match": 0.15,
        "experience_match": 0.00,
        "collaboration_match": 0.05
    }
}


# Restrict test evaluation to the current AI
# and the configuration selected during validation.

if SPLIT == "test":
    WEIGHT_CONFIGURATIONS = {
        method: weights
        for method, weights in WEIGHT_CONFIGURATIONS.items()
        if method in ["Current AI", SELECTED_METHOD]
    }


# ==========================================
# 2. LOAD ASSESSMENTS
# ==========================================

labels = pd.read_csv(
    OUTPUT_DIR / f"{SPLIT}_assessments.csv"
)

labels["relevance"] = pd.to_numeric(
    labels["relevance"],
    errors="coerce"
)

if not labels["relevance"].isin([0, 1, 2]).all():
    raise ValueError("Missing or invalid relevance assessments.")

if labels.duplicated(["project_id", "user_id"]).any():
    raise ValueError("Duplicate candidate assessments found.")


# ==========================================
# 3. EVALUATION METRICS
# ==========================================

def ndcg_at_k(recommended_ids, relevance, k=3):

    dcg = sum(
        (2 ** relevance[user_id] - 1) /
        math.log2(rank + 1)
        for rank, user_id in enumerate(
            recommended_ids[:k],
            start=1
        )
    )

    ideal = sorted(
        relevance.values(),
        reverse=True
    )[:k]

    idcg = sum(
        (2 ** value - 1) / math.log2(rank + 1)
        for rank, value in enumerate(ideal, start=1)
    )

    return dcg / idcg if idcg > 0 else 0.0


def precision_at_k(recommended_ids, relevance, k=3):

    highly_relevant = sum(
        relevance[user_id] == 2
        for user_id in recommended_ids[:k]
    )

    return highly_relevant / k


def mean_relevance(recommended_ids, relevance):

    if not recommended_ids:
        return 0.0

    return sum(
        relevance[user_id]
        for user_id in recommended_ids
    ) / len(recommended_ids)


# ==========================================
# 4. EVALUATE RANKING METHODS
# ==========================================

results = []
ranking_rows = []

for project_id in sorted(labels["project_id"].unique()):

    project_labels = labels[
        labels["project_id"] == project_id
    ]

    project_title = project_labels["project_title"].iloc[0]

    relevance = dict(zip(
        project_labels["user_id"],
        project_labels["relevance"]
    ))

    candidates = recommend_collaborators(
        project_id,
        top_n=len(users),
        verbose=False,
        mandatory_filters=True
    )

    baseline = filtered_baseline_recommendations(
        project_id,
        top_n=len(users),
        verbose=False
    )

    # Verify identical candidate pools.

    if set(candidates["user_id"]) != set(relevance):
        raise ValueError(
            f"AI candidate pool mismatch: {project_id}"
        )

    if set(baseline["user_id"]) != set(relevance):
        raise ValueError(
            f"Baseline candidate pool mismatch: {project_id}"
        )

    methods = {
        "Filtered Baseline": baseline.head(K)
    }

    # Recalculate scores using each configuration.

    for method, weights in WEIGHT_CONFIGURATIONS.items():

        if not math.isclose(sum(weights.values()), 1.0):
            raise ValueError(f"Invalid weights: {method}")

        ranked = candidates.copy()

        ranked["experimental_score"] = sum(
            weight * ranked[factor]
            for factor, weight in weights.items()
        )

        ranked = ranked.sort_values(
            by=["experimental_score", "user_id"],
            ascending=[False, True]
        )

        methods[method] = ranked.head(K)

    # Evaluate every method.

    for method, recommendations in methods.items():

        recommended_ids = recommendations[
            "user_id"
        ].tolist()

        results.append({

            "project_id": project_id,
            "project": project_title,
            "method": method,

            "precision_at_3": precision_at_k(
                recommended_ids,
                relevance,
                K
            ),

            "ndcg_at_3": ndcg_at_k(
                recommended_ids,
                relevance,
                K
            ),

            "mean_relevance": mean_relevance(
                recommended_ids,
                relevance
            )
        })

        for rank, user_id in enumerate(
            recommended_ids,
            start=1
        ):

            ranking_rows.append({
                "project_id": project_id,
                "project": project_title,
                "method": method,
                "rank": rank,
                "user_id": user_id,
                "relevance": relevance[user_id]
            })


# ==========================================
# 5. SUMMARIZE RESULTS
# ==========================================

comparison = pd.DataFrame(results)

summary = comparison.groupby("method")[
    [
        "precision_at_3",
        "ndcg_at_3",
        "mean_relevance"
    ]
].mean()

summary = summary.sort_values(
    by="ndcg_at_3",
    ascending=False
)

if SPLIT == "validation":

    ai_summary = summary.drop("Filtered Baseline")

    best_score = ai_summary["ndcg_at_3"].max()

    best_methods = [
        method
        for method, row in ai_summary.iterrows()
        if math.isclose(row["ndcg_at_3"], best_score)
    ]


# ==========================================
# 6. DISPLAY RESULTS
# ==========================================

print("\n=== CoFound Ranking Weight Experiment ===")

print("Evaluation dataset:", SPLIT.capitalize())
print("Projects:", labels["project_id"].nunique())
print("Candidate assessments:", len(labels))

print("\n=== NDCG@3 by Project ===")

print(
    comparison.pivot(
        index="project",
        columns="method",
        values="ndcg_at_3"
    ).round(4).to_string()
)

print(f"\n=== Overall {SPLIT.capitalize()} Results ===")
print(summary.round(4).to_string())

if SPLIT == "validation":

    print("\n=== Best AI Configuration(s) ===")

    for method in best_methods:
        print(method)

    print("Validation NDCG@3:", round(best_score, 4))

else:

    print("\n=== Previously Selected Configuration ===")
    print(SELECTED_METHOD)

    current_score = summary.loc[
        "Current AI", "ndcg_at_3"
    ]

    selected_score = summary.loc[
        SELECTED_METHOD, "ndcg_at_3"
    ]

    baseline_score = summary.loc[
        "Filtered Baseline", "ndcg_at_3"
    ]

    print("Current AI NDCG@3:", round(current_score, 4))
    print("Selected AI NDCG@3:", round(selected_score, 4))
    print("Filtered Baseline NDCG@3:", round(baseline_score, 4))

    if current_score > 0:

        improvement = (
            (selected_score - current_score)
            / current_score
        ) * 100

        print(
            "Relative change over Current AI:",
            f"{improvement:.2f}%"
        )

    print(
        "Difference from Filtered Baseline:",
        round(selected_score - baseline_score, 4)
    )


print("\n=== Evaluation Notes ===")
print("All methods use identical eligible candidate pools.")
print("Precision@3 counts highly suitable candidates.")
print("NDCG@3 uses graded relevance from 0 to 2.")
print("Relevance assessments are AI-assisted.")
print("Test-set assessments are not used for weight selection.")


# ==========================================
# 7. SAVE EXPERIMENT RESULTS
# ==========================================

comparison.to_csv(
    OUTPUT_DIR / f"{SPLIT}_comparison.csv",
    index=False
)

summary.round(4).to_csv(
    OUTPUT_DIR / f"{SPLIT}_summary.csv"
)

pd.DataFrame(ranking_rows).to_csv(
    OUTPUT_DIR / f"{SPLIT}_rankings.csv",
    index=False
)

print("\nExperiment results successfully saved.")