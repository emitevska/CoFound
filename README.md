
<div align="center">

<img src="assets/logo.svg" alt="CoFound Logo" width="260">

# AI Project & Collaborator Matching Platform

**Connect. Collaborate. Create.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)

An intelligent web platform for discovering suitable project collaborators through explainable AI recommendations.

**200 Synthetic Profiles | 30 Projects | 6,000 Evaluation Combinations**

</div>

---

## Table of Contents

- [Project Overview](#project-overview)
- [Problem and Objectives](#problem-and-objectives)
- [Main Features](#main-features)
- [Technologies Used](#technologies-used)
- [System Architecture](#system-architecture)
- [AI Methodology](#ai-methodology)
- [Dataset](#dataset)
- [Experimental Evaluation](#experimental-evaluation)
- [Error Analysis](#error-analysis)
- [Project Structure](#project-structure)
- [Installation and Execution](#installation-and-execution)
- [Testing and Validation](#testing-and-validation)
- [Application Preview](#application-preview)
- [Limitations](#limitations)
- [Ethical Considerations](#ethical-considerations)
- [Future Improvements](#future-improvements)
- [AI Usage Disclosure](#ai-usage-disclosure)
- [Author](#author)

---

## Project Overview

CoFound is an AI-powered web application designed to help people discover suitable collaborators for their projects.

The platform analyzes project requirements and user profiles to recommend potential collaborators based on technical skills, interests, professional experience, availability, preferred roles, and collaboration preferences.

CoFound combines content-based recommendation techniques, weighted compatibility scoring, and mandatory eligibility filters to generate explainable recommendations.

The application integrates an SQLite database, user authentication, personal profile management, and project management into a functional web interface.

## Problem and Objectives

Finding suitable collaborators can be difficult, especially when projects require specific technical skills, professional experience, and time commitment.

CoFound aims to simplify this process by automatically identifying and ranking candidates whose profiles match project requirements.

The platform is intended for students, developers, designers, entrepreneurs, freelancers, and other professionals interested in project collaboration.

The main objectives are:

- Simplify the process of finding suitable collaborators.
- Automatically analyze project requirements and user profiles.
- Provide personalized and explainable recommendations.
- Reduce recommendations that do not satisfy mandatory requirements.
- Compare AI-based matching with a simpler skill-based baseline.
- Provide a functional and accessible web application.

## Main Features

| Feature | Description |
|---|---|
| User Authentication | Account registration, login, and logout with securely hashed passwords. |
| Overview Dashboard | Dataset statistics, featured projects, and platform information. |
| My Profile | Create, view, and update a personal collaborator profile. |
| Community | Browse, search, and filter available collaborator profiles. |
| Projects | Explore existing projects and publish new project ideas. |
| My Projects | View, edit, and delete personally owned projects. |
| AI Matching | Generate up to three eligible collaborator recommendations. |
| Explainable Recommendations | Display matching scores and individual matching factors. |
| Eligibility Filtering | Validate skills, experience, and availability requirements. |
| Database Persistence | Store accounts, profiles, and projects in SQLite. |
| Account Authorization | Restrict personal profile and project management to the corresponding account. |
| Input Validation | Validate required information and display appropriate feedback. |
| No-Match Handling | Inform users when no eligible collaborators are available. |

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application logic and recommendation algorithms |
| Streamlit | Interactive web application |
| Scikit-learn | TF-IDF vectorization and cosine similarity |
| Pandas | Data processing and analysis |
| NumPy | Numerical calculations and evaluation metrics |
| SQLite | Persistent relational database |
| HTML and CSS | Interface styling and visual customization |
| Hashlib and HMAC | Password hashing and verification |
| CSV | Synthetic datasets and experimental results |
| Git and GitHub | Version control and project management |
| Visual Studio Code | Development environment |

## System Architecture

CoFound is organized into four main components.

| Component | Responsibility |
|---|---|
| Presentation Layer | Streamlit interface, navigation, forms, and recommendation visualization. |
| Authentication Layer | User registration, login, password hashing, and account verification. |
| Application and AI Layer | Profile and project management, eligibility filtering, similarity calculations, and recommendation ranking. |
| Data Layer | SQLite database for persistent application data and CSV files for reproducible experiments. |

```mermaid
flowchart TD
    A[User] --> B[Streamlit Web Application]
    B --> C[Authentication Module]
    B --> D[Profile and Project Management]
    B --> E[AI Matching Engine]
    C --> F[(SQLite Database)]
    D --> F
    F --> E
    E --> G[TF-IDF and Cosine Similarity]
    E --> H[Eligibility Filtering]
    G --> I[Weighted Ranking]
    H --> I
    I --> J[Top 3 Recommendations]
    J --> B
    K[Original CSV Dataset] --> L[Experimental Evaluation]
    K --> F
```

### Database Design

The SQLite database contains three main tables:

| Table | Purpose |
|---|---|
| accounts | Stores registered account information and hashed passwords. |
| user_profiles | Stores collaborator profiles and their associated accounts. |
| projects | Stores project information and project ownership. |

Each registered account can create one personal collaborator profile and manage multiple personal projects.

The original synthetic profiles and projects are imported from CSV files during database initialization.

The local database is excluded from version control to avoid uploading account information and locally created records.

## AI Methodology

CoFound uses a content-based recommendation approach that combines textual similarity with structured profile and project information.

### Skill normalization

`skill_normalization.py` trims and lowercases skills, collapses whitespace, removes duplicates and treats missing entries as empty. JS, TS, ML, ReactJS, K8s and Postgres map to JavaScript, TypeScript, Machine Learning, React, Kubernetes and PostgreSQL. Java remains distinct from JavaScript, as does React from React Native. Skill coverage is the fraction of distinct required skills matched.

### TF-IDF

The vectorizer fits each project description, category and normalized skills together with candidate skills, interests and preferred project types. It uses unigrams and bigrams, sublinear term frequency and English stop words. An empty vocabulary yields zero text similarity.

Term Frequency–Inverse Document Frequency converts project descriptions, required skills, and user profile information into numerical vectors.

TF-IDF gives greater importance to relevant terms while reducing the influence of frequently occurring words.

### Cosine Similarity

Cosine similarity measures the textual similarity between project requirements and candidate profiles.

A higher similarity value indicates a stronger textual relationship between the project and the candidate.

### Weighted Matching

Skill-focused AI displays seven factors. Five contribute points. Experience and availability are mandatory checks.

| Matching Factor | Weight |
|---|---:|
| Text similarity | 20% |
| Skill matching | 50% |
| Interest matching | 10% |
| Availability matching | 0% |
| Role matching | 15% |
| Experience matching | 0% |
| Collaboration preference | 5% |
| **Total** | **100%** |

The final score is calculated as:

```text
Final Score = 100 * (
    0.20 * Text Similarity
  + 0.50 * Skill Match
  + 0.10 * Interest Match
  + 0.00 * Availability Match
  + 0.15 * Role Match
  + 0.00 * Experience Match
  + 0.05 * Collaboration Match
)
```

The matching weights are manually defined rather than learned through model training.

Matching scores represent weighted compatibility scores, not probabilities of successful collaboration.

### Mandatory Eligibility Filters

Before a candidate can be recommended, they must:

1. Match at least two required skills, or all required skills if fewer than two are specified.
2. Meet the minimum experience requirement.
3. Have sufficient weekly availability.

Projects with no required skills or invalid weekly hours return no matches. Eligible candidates are sorted by descending score with ascending user ID breaking ties.

The system returns up to three recommendations. If no eligible candidates are available, an appropriate message is displayed instead of recommending unsuitable candidates.

### Recommendation Workflow

```mermaid
flowchart LR
    A[Project Requirements] --> C[Data Processing]
    B[Candidate Profiles] --> C
    C --> D[Matching Factors]
    D --> E[Eligibility Filtering]
    E --> F[Weighted Ranking]
    F --> G[Top 3 Candidates]
    G --> H[Score Explanations]
```

## Dataset

The synthetic dataset was progressively expanded throughout project development.

| Development Stage | User Profiles | Projects |
|---|---:|---:|
| Initial prototype | 5 | 2 |
| Expanded prototype | 40 | 10 |
| Final evaluation dataset | 200 | 30 |

The final evaluation dataset contains 6,000 possible user-project combinations.

### User Profiles

Source: [`data/user_profiles.csv`](data/user_profiles.csv)

Each profile contains:

- User ID and name
- Technical skills
- Interests
- Experience level
- Weekly availability
- Preferred professional role
- Preferred project types
- Collaboration mode
- Location

### Projects

Source: [`data/projects.csv`](data/projects.csv)

Each project contains:

- Project ID and title
- Project description
- Required skills
- Project category
- Required professional role
- Minimum experience
- Required weekly availability
- Collaboration mode
- Location

The dataset contains synthetic profiles and projects created for development, testing, and experimental evaluation.

The application uses SQLite for live data storage. Therefore, the number of profiles and projects displayed in the application may increase when users create new records.

Experimental evaluation continues to use the fixed original dataset of 200 profiles and 30 projects to maintain consistent comparison conditions.

## Experimental Evaluation

### Graded top-three ranking

The [ranking files](experiments/ranking_evaluation/) contain all eligible pairs for three validation projects (FitTrack, DesignHub and ChatAssist, 27 assessments) and three separate test projects (SmartStudy, HabitHero and CityExplorer, 25 assessments). ChatGPT assisted all 52 grades and reasons. No independent human validation was performed.

The filtered baseline ranks by normalized skill coverage under the same three eligibility checks. Both pools matched across 30 synthetic projects. Each project contributes equally. Precision@3 counts grade 2 hits divided by three. NDCG@3 discounts gains of 0, 1 and 3 for grades 0, 1 and 2 by log2(rank + 1), then divides by the ideal discounted gain among assessed candidates. Mean relevance averages the returned grades.

| Split | Method | Precision@3 | NDCG@3 | Mean relevance |
|---|---|---:|---:|---:|
| Validation | Filtered Baseline | 0.7778 | 1.0000 | 1.7778 |
| Validation | Skill-focused AI | 0.7778 | 1.0000 | 1.7778 |
| Validation | Balanced AI | 0.6667 | 0.9342 | 1.6667 |
| Validation | Text-focused AI | 0.4444 | 0.8299 | 1.4444 |
| Validation | Current AI | 0.4444 | 0.8163 | 1.4444 |
| Test | Filtered Baseline | 0.7778 | 0.9220 | 1.7778 |
| Test | Skill-focused AI | 0.7778 | 0.8764 | 1.7778 |
| Test | Current AI | 0.5556 | 0.7584 | 1.5556 |

Current AI names the frozen pre-selection weights in `evaluate_ranking_weights.py`. Skill-focused AI had the highest validation NDCG among AI configurations and was selected before test review. An initial test run accidentally included Balanced and Text-focused AI. The three `archive_test_*.csv` files preserve that run alongside validation backups. The extra results did not inform selection. The corrected test limits comparison to the three intended methods.

Using unrounded scores, Skill-focused AI improved test NDCG by 15.55% relative to Current AI. The filtered baseline scored 0.0456 higher than Skill-focused AI. Six synthetic projects with AI-assisted grades provide exploratory evidence only.

### Rule-based eligibility

The current `experiments/eligibility_*.csv` run compares simple overlap, ungated Skill-focused AI and filtered Skill-focused AI. They returned 55, 55 and 0 invalid recommendations respectively. The original label generator uses lowercase literal skills, so aliases in future datasets could disagree with normalized matching. These checks measure compliance with rules and cannot establish real-world suitability.

### Historical results

The following tables and Error Analysis preserve the earlier experiment. Original AI and Improved AI refer only to that historical implementation. See also [the pre-improvement files](experiments/before_improvements/).

Three recommendation methods were compared using the same dataset and evaluation criteria.

| Method | Description |
|---|---|
| Baseline | Simple skill-overlap matching. |
| Original AI | TF-IDF, cosine similarity, and weighted ranking without mandatory eligibility filtering. |
| Improved AI | Weighted ranking combined with mandatory eligibility filters. |

The evaluation dataset contains:

- 178 eligible user-project combinations.
- 5,822 ineligible user-project combinations.
- 6,000 total combinations.

### Evaluation Results

| Metric | Baseline | Original AI | Improved AI |
|---|---:|---:|---:|
| Precision@3 | 0.389 | 0.533 | 0.767 |
| Recall@3 | 0.343 | 0.503 | 0.688 |
| MRR | 0.500 | 0.717 | 0.967 |
| NDCG@3 | 0.450 | 0.657 | 1.000 |
| Recommendation validity | 38.89% | 53.33% | 100% |
| Project coverage | 100% | 100% | 96.67% |

### Recommendation Quality

| Result | Baseline | Original AI | Improved AI |
|---|---:|---:|---:|
| Total recommendations | 90 | 90 | 69 |
| Valid recommendations | 35 | 48 | 69 |
| Invalid recommendations | 55 | 42 | 0 |
| Projects covered | 30 | 30 | 29 |

The improved method eliminated invalid recommendations under the defined eligibility criteria.

Project coverage decreased slightly because the improved method avoids returning recommendations when no eligible candidates are available.

Precision@3 uses a fixed denominator of three, including projects where fewer than three eligible recommendations are available.

### Interpretation

The experimental results demonstrate improved compliance with mandatory project requirements.

However, the evaluation labels are generated using predefined eligibility rules that are also used by the improved algorithm. Consequently, the reported validity and ranking metrics do not independently establish real-world recommendation quality.

Independent human evaluation would be required to determine whether the ranking produces more suitable collaborators in practical situations.

### Experimental Files

- [Evaluation labels](data/evaluation_labels.csv)
- [Comparison results](data/comparison_results.csv)
- [Experiment summary](experiments/experiment_summary.csv)
- [Recommendation quality](experiments/recommendation_quality.csv)

## Error Analysis

An error analysis was performed to identify the most common reasons for invalid recommendations.

| Error Type | Baseline | Original AI | Improved AI |
|---|---:|---:|---:|
| Insufficient skills | 0 | 1 | 0 |
| Insufficient experience | 25 | 11 | 0 |
| Insufficient availability | 52 | 35 | 0 |
| Total invalid recommendations | 55 | 42 | 0 |

Insufficient availability was the most common reason for invalid recommendations.

Individual error counts may overlap because a candidate can fail multiple requirements.

The improved method eliminated these eligibility violations through mandatory filtering.

Detailed results:

- [Error analysis](experiments/error_analysis.csv)
- [Error summary](experiments/error_summary.csv)

## Project Structure

```text
CoFound/
│
├── .streamlit/
│   └── config.toml
├── assets/
│   ├── logo.svg
│   └── styles.css
├── data/
│   ├── original/
│   ├── version_1/
│   ├── user_profiles.csv
│   ├── projects.csv
│   ├── evaluation_labels.csv
│   └── comparison_results.csv
├── docs/
│   └── test_log.csv
├── evidence/
│   ├── Development screenshots
│   └── final_testing/
├── experiments/
│   ├── before_improvements/
│   ├── ranking_evaluation/
│   ├── Eligibility evaluation results
│   ├── Historical evaluation results
│   └── Evaluation preparation scripts
├── app.py
├── auth.py
├── database.py
├── matching.py
├── baseline.py
├── skill_normalization.py
├── generate_dataset.py
├── create_evaluation.py
├── compare_methods.py
├── evaluate_ranking_weights.py
├── error_analysis.py
├── test_ownership.py
├── verify_cofound.py
├── requirements.txt
├── .gitignore
└── README.md
```

The tree shows the original layout. Additional root files include `skill_normalization.py`, `evaluate_ranking_weights.py` and `verify_cofound.py`. The experiments directory also holds preparation and assessment scripts, `before_improvements/`, `ranking_evaluation/` and the separate eligibility outputs.

### Main Application Files

| File | Responsibility |
|---|---|
| app.py | Streamlit interface and application functionality |
| auth.py | Registration, authentication, and password verification |
| database.py | Database initialization, queries, and persistent storage |
| matching.py | AI recommendation algorithm |
| baseline.py | Skill-based recommendation baseline |
| generate_dataset.py | Synthetic dataset generation |
| create_evaluation.py | Generation of rule-based evaluation labels |
| compare_methods.py | Recommendation method comparison |
| error_analysis.py | Analysis of invalid recommendations |
| test_ownership.py | Database-level project ownership tests |
| skill_normalization.py | Skill normalization and alias recognition |
| evaluate_ranking_weights.py | Validation and test evaluation of ranking configurations |
| verify_cofound.py | Automated functional and algorithm verification |

## Installation and Execution

### Prerequisites

- Python 3.14.5 (tested version)
- Python package manager (pip)
- Git
- A modern web browser

### Tested Dependency Versions

| Library | Version |
|---|---|
| Pandas | 3.0.3 |
| NumPy | 2.4.6 |
| Scikit-learn | 1.9.0 |
| Streamlit | 1.58.0 |

The direct dependencies are pinned in `requirements.txt` to improve reproducibility.

### Step 1 — Clone the Repository

```powershell
git clone https://github.com/emitevska/CoFound.git
cd CoFound
```

### Step 2 — Install Dependencies

```powershell
py -m pip install -r requirements.txt
```

### Step 3 — Initialize the Database

```powershell
py database.py
```

This creates the local SQLite database and imports the original synthetic profiles and projects.

### Step 4 — Start the Application

```powershell
py -m streamlit run app.py
```

The application normally opens at:

```text
http://localhost:8501
```

If the default port is unavailable, use:

```powershell
py -m streamlit run app.py --server.port 8502
```

### Step 5 — Create an Account

Register a new account using a valid email address and a password containing at least eight characters.

After registration, log in to access the application.

### Run the Matching Algorithm

```powershell
py matching.py
```

### Reproduce the Experimental Evaluation

```powershell
py evaluate_ranking_weights.py --split validation
py evaluate_ranking_weights.py --split test
py create_evaluation.py
py compare_methods.py
py error_analysis.py
```

Run from the repository root. The first two commands read the supplied grades and refresh the split comparison, rankings and summary. The last three generate separate eligibility files. Back up any new results you want to retain before rerunning. Historical paths stay unchanged.

For provenance only, `py -m experiments.prepare_ranking_evaluation` prepares missing templates. The original grade entry scripts are available as `py -m experiments.save_validation_assessments` and `py -m experiments.save_test_assessments`. They reject populated grades. Reproduction needs neither preparation nor grade entry.

### Run Ownership Tests

```powershell
py verify_cofound.py
```

The suite runs `test_ownership.py` inside a temporary seeded database with two disposable accounts. Running the ownership script directly writes to the configured database. The suite also exercises Streamlit AppTest and reads live matching inputs in SQLite read-only mode when the database exists.

On systems where the `py` launcher is unavailable, use `python` instead.

## Testing and Validation

Functional, automated, and experimental testing was performed throughout project development.

Final manual browser testing was conducted on December 16, 2026, covering authentication, profile management, community search and filtering, project management, AI recommendations, account isolation, and database persistence.

### Final Testing Summary

| Status | Number of Records |
|---|---:|
| Passed | 87 |
| Partially verified | 3 |
| Unverified | 1 |
| Known limitation | 1 |
| **Total** | **92** |

The test log contains 51 earlier development and automated test records and 41 additional final browser testing records.

### Automated Verification

The `verify_cofound.py` suite verifies skill normalization, matching edge cases, mandatory eligibility filters, deterministic ranking, authentication, profile management, project management, account isolation, and recommendation generation.

Database-level ownership tests also confirm that unauthorized project updates and deletions are rejected.

### Final Browser Testing

The main application workflows were successfully exercised in the browser. Remaining verification gaps concern the complete matching score breakdown, browser-level skill alias recognition, combined community filters, and the complete About CoFound content.

A minor responsiveness limitation was observed when the application was displayed in a narrow browser window. The full desktop layout was reported to display correctly.

### Testing Evidence

- [Complete test log](docs/test_log.csv)
- [Final browser testing screenshots](evidence/final_testing/)
- [Automated verification script](verify_cofound.py)
- [Ownership tests](test_ownership.py)

The final testing evidence includes 30 screenshots demonstrating successful operations, input validation, AI recommendations, and account isolation.

These results reflect local academic prototype testing rather than comprehensive production security, usability, or performance testing.

## Application Preview

Development screenshots and recommendation examples are available in the [`evidence/`](evidence/) folder.

The [`evidence/final_testing/`](evidence/final_testing/) folder contains 30 screenshots collected during final browser testing.

The application contains the following main pages:

- Login and Registration
- Overview
- My Profile
- Community
- Projects
- My Projects
- AI Matching
- About CoFound

## Limitations

- The dataset contains synthetic rather than real-world profiles.
- Eligibility labels use predefined rules. Graded ranking uses AI-assisted judgments.
- Independent human validation of recommendation quality has not been completed.
- Matching weights are manually selected.
- Skill matching relies on exact normalized skill names.
- Experience is represented through predefined categories.
- Location is stored but is not currently included in the matching score.
- The system may recommend a project owner's own profile.
- The application is designed as a local academic prototype.
- Authentication does not currently include email verification, password recovery, or login rate limiting.
- Large-scale performance and production security testing have not been conducted.
- Some interface elements may display incorrectly in narrow browser windows.
- Three test records remain partially verified, and one remains unverified.
- Rule-based evaluation labels may not recognize all skill aliases supported by the matching algorithm.

## Ethical Considerations

CoFound is designed to support human decision-making rather than automatically select collaborators.

Matching scores and individual matching factors are displayed to help users understand the recommendations.

Community profiles are visible to other signed-in users. Avoid entering sensitive information or sharing the SQLite file. Review recommendations with the people involved and confirm availability before deciding.

Synthetic data is used during development and evaluation to reduce privacy risks.

Passwords are stored as salted hashes rather than plain text. The local database is excluded from the public repository.

Recommendations do not guarantee successful collaboration. The final decision remains with the user.

## Future Improvements

Potential future improvements include:

- Independent human evaluation using real collaboration scenarios.
- Expansion of the dataset using voluntarily provided real-world information.
- Semantic matching using more advanced language models.
- Learning matching weights from user feedback.
- Location-based and collaboration-mode filtering.
- Excluding project owners from their own recommendations.
- Email verification and password recovery.
- Messaging between project owners and collaborators.
- Cloud deployment and production-level security improvements.

## AI Usage Disclosure

ChatGPT was used during project development for brainstorming, technical guidance, synthetic data generation, code suggestions and generation, debugging, interface development, evaluation planning, and documentation assistance.

## Project Status

**Current stage:** Functional AI-powered web application prototype.

Implemented components include the expanded dataset, AI recommendation algorithm, baseline comparison, experimental evaluation, error analysis, Streamlit interface, SQLite database, user authentication, personal profile management, project management, and local functionality testing.

## 

**Emilija Mitevska**

ID: 131766

Course: Introduction to Artificial Intelligence 

Academic Year: 2026/2027

GitHub: [emitevska](https://github.com/emitevska)

---

<div align="center">

**CoFound — Connect. Collaborate. Create.**

Developed as an academic project for Introduction to Artificial Intelligence.

</div>
