"""Run with python verify_cofound.py. All writes use a temporary database."""
import runpy
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
from streamlit.testing.v1 import AppTest

import auth
import database as db
from baseline import filtered_baseline_recommendations
from matching import projects, users, recommend_collaborators
from skill_normalization import normalize_skills


def rank(pid, profiles=users, records=projects, n=3):
    return recommend_collaborators(pid, n, False, True, profiles, records)


def check_matching():
    assert normalize_skills(" JS, js, TS, ML, ReactJS, K8s, Postgres ") == {
        "javascript", "typescript", "machine learning", "react", "kubernetes", "postgresql"}
    assert len(normalize_skills("Java, JavaScript, React, React Native")) == 4
    for missing in (None, "", float("nan")):
        assert not normalize_skills(missing)
    assert rank("invalid").empty and rank("P001", pd.DataFrame()).empty
    assert rank("P001", records=pd.DataFrame()).empty
    assert len(projects) == 30 and len(users) == 200
    for pid in projects.project_id:
        full = rank(pid, n=len(users))
        baseline = filtered_baseline_recommendations(pid, len(users), False)
        assert set(full.user_id) == set(baseline.user_id), pid
        assert full.match_score.between(0, 100).all()
        expected = (.2*full.text_similarity + .5*full.skill_match + .1*full.interest_match
                    + .15*full.role_match + .05*full.collaboration_match)
        assert (expected - full.final_score).abs().lt(1e-12).all()
        assert list(rank(pid).user_id) == list(full.head(3).user_id)
    for pid, count in [("P001", 3), ("P002", 3), ("P013", 0)]:
        result = rank(pid)
        print(pid, list(result.user_id))
        assert len(result) == count
    p = projects.iloc[[1]].copy()
    u = users.head(4).assign(skills="Python, ML", availability=8, experience="Intermediate")
    u.loc[1, "availability"] = 7
    u.loc[2, "experience"] = "Beginner"
    u.loc[3, "skills"] = "Python, Python"
    assert list(rank("P002", u, p).user_id) == ["U001"]
    assert len(rank("P002", u, p.assign(required_skills="Python"))) == 2
    assert rank("P002", u, p.assign(required_skills="")).empty
    blank = u.assign(skills="the", interests="", preferred_project_types="")
    empty = p.assign(required_skills="the", description="", category="")
    result = rank("P002", blank, empty)
    assert len(result) == 2 and result.text_similarity.eq(0).all()
    ties = pd.concat([u.iloc[[0]].assign(user_id=i) for i in ("B", "A")])
    assert list(rank("P002", ties, p).user_id) == ["A", "B"]
    print("Matching checks and 30 pool comparisons passed")


def check_live():
    def readonly():
        return sqlite3.connect(db.DB_PATH.as_uri() + "?mode=ro", uri=True)
    with patch.object(db, "get_connection", readonly):
        profiles, records = db.load_users(), db.load_projects()
    for pid in records.project_id:
        result = rank(pid, profiles, records)
        assert len(result) <= 3 and result.match_score.between(0, 100).all()
    print("Read-only SQLite profiles/projects", len(profiles), len(records))


def check_app():
    db.initialize_database()
    db.import_csv_data()
    at = AppTest.from_file("app.py", default_timeout=20).run()

    def click(label):
        next(b for b in at.button if b.label == label).click().run()
        assert not at.exception, at.exception
    email, password = "sample@example.org", "TestPass42"
    for key, value in [("register_email", email), ("register_password", password),
                       ("confirm_password", password)]:
        at.text_input(key=key).input(value)
    click("Create account")
    assert at.success
    click("Create account")
    assert at.error
    at.text_input(key="login_email").input(email)
    at.text_input(key="login_password").input("incorrect")
    click("Log in")
    assert at.error and at.session_state.account is None
    at.text_input(key="login_password").input(password)
    click("Log in")
    owner = at.session_state.account["account_id"]
    assert auth.register_user("other@example.org", password)[0]
    other = auth.login_user("other@example.org", password)["account_id"]
    runpy.run_path("test_ownership.py")
    click("My Profile")
    at.text_input[0].input("Tester")
    for field in at.multiselect:
        field.select(field.options[0])
    click("Create profile")
    assert db.get_user_profile(owner)["name"] == "Tester"
    at.text_input[0].input("Edited")
    click("Save changes")
    assert db.get_user_profile(other) is None
    click("Projects")
    next(t for t in at.text_input if t.label == "Project title *").input("Created")
    at.text_area[0].input("Test study assistant")
    at.multiselect[0].select("Python")
    click("Publish project")
    saved = db.get_my_projects(owner)[0]
    assert saved["title"] == "Created"
    pid = saved["project_id"]
    click("My Projects")
    at.text_input[0].input("Edited project")
    click("Save changes")
    assert db.get_my_projects(owner)[0]["title"] == "Edited project"
    assert len(rank(pid, db.load_users(), db.load_projects())) == 3
    for page in ("My Profile", "My Projects", "About CoFound", "Overview"):
        click(page)
        assert at.session_state.page == page and not at.error
    for page, query, option, absent in [
        ("Community", "Elena", "Backend Developer", "No collaborators found"),
        ("Projects", "FitTrack", "E-commerce", "No projects found")]:
        click(page)
        at.text_input[0].input(query).run()
        assert query in str([item.proto for item in at.get("html")])
        at.selectbox[0].select(option).run()
        assert absent in str([item.proto for item in at.get("html")]), page
    click("AI Matching")
    at.selectbox(key="matching_selector").select("P001").run()
    click("Find AI collaborators")
    assert at.caption.values.count("Scoring weight: 50%") == 3
    at.selectbox(key="matching_selector").select("P013").run()
    click("Find AI collaborators")
    assert "No suitable collaborators found" in str([item.proto for item in at.get("html")])
    at.selectbox(key="matching_selector").select(pid).run()
    click("Find AI collaborators")
    assert at.caption.values.count("Scoring weight: 50%") == 3
    click("Log out")
    assert at.session_state.account is None
    assert auth.login_user(email, password)["account_id"] == owner
    assert db.get_user_profile(owner)["name"] == "Edited"
    at.text_input(key="login_email").input(email)
    at.text_input(key="login_password").input(password)
    click("Log in")
    assert at.session_state.account["account_id"] == owner
    assert db.get_my_projects(owner)[0]["title"] == "Edited project"
    # Finish on deletion. AppTest retains stale form widgets after the last project disappears.
    click("My Projects")
    at.checkbox[0].check().run()
    click("Delete permanently")
    assert not db.get_my_projects(owner)
    print("Isolated app and storage checks passed")


if __name__ == "__main__":
    check_matching()
    if db.DB_PATH.exists():
        check_live()
    with TemporaryDirectory() as tmp, patch.object(db, "DB_PATH", Path(tmp) / "test.db"):
        check_app()
