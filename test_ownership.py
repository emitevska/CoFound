import database

connection = database.get_connection()

try:
    accounts = connection.execute("""
        SELECT account_id, email
        FROM accounts
        ORDER BY account_id
    """).fetchall()
finally:
    connection.close()

assert len(accounts) >= 2, "Two accounts are required."

owner_id = accounts[0]["account_id"]
other_id = accounts[1]["account_id"]

project = {
    "title": "Temporary Ownership Test",
    "description": "Temporary project for authorization testing.",
    "required_skills": "Python, Flask",
    "category": "Web Development",
    "required_role": "Backend Developer",
    "required_experience": "Beginner",
    "hours_per_week": 10,
    "collaboration_mode": "Remote",
    "location": "Tetovo"
}

project_id = database.save_project(project, owner_id)

try:
    updated = database.update_project(
        project_id, other_id, project
    )

    assert not updated
    print("Unauthorized update: PASSED")

    deleted = database.delete_project(
        project_id, other_id
    )

    assert not deleted
    print("Unauthorized deletion: PASSED")

    owner_projects = database.get_my_projects(owner_id)

    assert any(
        p["project_id"] == project_id
        for p in owner_projects
    )

    print("Owner access: PASSED")

    other_projects = database.get_my_projects(other_id)

    assert not any(
        p["project_id"] == project_id
        for p in other_projects
    )

    print("Account isolation: PASSED")

finally:
    removed = database.delete_project(project_id, owner_id)
    assert removed, "Test project cleanup failed."
    print("Test project cleanup: PASSED")