import sqlite3
import csv
from pathlib import Path

# File paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

DB_PATH = DATA_DIR / "cofound.db"
USERS_CSV = DATA_DIR / "user_profiles.csv"
PROJECTS_CSV = DATA_DIR / "projects.csv"


# Connect to the SQLite database
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# Create database tables
def initialize_database():
    connection = get_connection()

    try:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                account_id INTEGER UNIQUE,
                name TEXT NOT NULL,
                skills TEXT NOT NULL,
                interests TEXT,
                experience TEXT NOT NULL,
                availability INTEGER NOT NULL,
                preferred_role TEXT,
                preferred_project_types TEXT,
                collaboration_mode TEXT,
                location TEXT,
                FOREIGN KEY (account_id)
                    REFERENCES accounts(account_id)
            );

            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                owner_id INTEGER,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                required_skills TEXT NOT NULL,
                category TEXT,
                required_role TEXT,
                required_experience TEXT NOT NULL,
                hours_per_week INTEGER NOT NULL,
                collaboration_mode TEXT,
                location TEXT,
                FOREIGN KEY (owner_id)
                    REFERENCES accounts(account_id)
            );
        """)

        connection.commit()

    finally:
        connection.close()


# Import existing CSV data
def import_csv_data():
    connection = get_connection()

    try:
        # Import user profiles
        with open(USERS_CSV, encoding="utf-8-sig", newline="") as file:
            users = csv.DictReader(file)

            for user in users:
                connection.execute("""
                    INSERT INTO user_profiles (
                        user_id,
                        name,
                        skills,
                        interests,
                        experience,
                        availability,
                        preferred_role,
                        preferred_project_types,
                        collaboration_mode,
                        location
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(user_id) DO NOTHING
                """, (
                    user["user_id"],
                    user["name"],
                    user["skills"],
                    user["interests"],
                    user["experience"],
                    int(user["availability"]),
                    user["preferred_role"],
                    user["preferred_project_types"],
                    user["collaboration_mode"],
                    user["location"]
                ))

        # Import projects
        with open(PROJECTS_CSV, encoding="utf-8-sig", newline="") as file:
            projects = csv.DictReader(file)

            for project in projects:
                connection.execute("""
                    INSERT INTO projects (
                        project_id,
                        title,
                        description,
                        required_skills,
                        category,
                        required_role,
                        required_experience,
                        hours_per_week,
                        collaboration_mode,
                        location
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(project_id) DO NOTHING
                """, (
                    project["project_id"],
                    project["title"],
                    project["description"],
                    project["required_skills"],
                    project["category"],
                    project["required_role"],
                    project["required_experience"],
                    int(project["hours_per_week"]),
                    project["collaboration_mode"],
                    project["location"]
                ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Display database information
def show_database_summary():
    connection = get_connection()

    try:
        users = connection.execute(
            "SELECT COUNT(*) FROM user_profiles"
        ).fetchone()[0]

        projects = connection.execute(
            "SELECT COUNT(*) FROM projects"
        ).fetchone()[0]

        accounts = connection.execute(
            "SELECT COUNT(*) FROM accounts"
        ).fetchone()[0]

        print("\n--- CoFound Database Summary ---")
        print(f"Database: {DB_PATH.name}")
        print(f"User profiles: {users}")
        print(f"Projects: {projects}")
        print(f"Registered accounts: {accounts}")
        print("--------------------------------")

    finally:
        connection.close()

# Load user profiles from SQLite
def load_users():
    import pandas as pd

    connection = get_connection()

    try:
        return pd.read_sql_query("""
            SELECT
                user_id,
                name,
                skills,
                interests,
                experience,
                availability,
                preferred_role,
                preferred_project_types,
                collaboration_mode,
                location
            FROM user_profiles
            ORDER BY user_id
        """, connection)

    finally:
        connection.close()


# Load projects from SQLite
def load_projects():
    import pandas as pd

    connection = get_connection()

    try:
        return pd.read_sql_query("""
            SELECT
                project_id,
                title,
                description,
                required_skills,
                category,
                required_role,
                required_experience,
                hours_per_week,
                collaboration_mode,
                location
            FROM projects
            ORDER BY project_id
        """, connection)

    finally:
        connection.close()

# ==========================================
# PERSONAL PROFILE MANAGEMENT
# ==========================================

# Get the profile belonging to an account
def get_user_profile(account_id):

    connection = get_connection()

    try:

        profile = connection.execute("""
            SELECT *
            FROM user_profiles
            WHERE account_id = ?
        """, (account_id,)).fetchone()

        if profile is None:
            return None

        return dict(profile)

    finally:
        connection.close()


# Create a new personal profile
def save_user(profile, account_id):

    if account_id is None:
        raise ValueError("An account is required.")

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        existing_profile = connection.execute("""
            SELECT user_id
            FROM user_profiles
            WHERE account_id = ?
        """, (account_id,)).fetchone()

        if existing_profile is not None:
            raise ValueError(
                "This account already has a profile."
            )

        last_id = connection.execute("""
            SELECT MAX(CAST(SUBSTR(user_id, 2) AS INTEGER))
            FROM user_profiles
        """).fetchone()[0]

        user_id = f"U{(last_id or 0) + 1:03d}"

        connection.execute("""
            INSERT INTO user_profiles (
                user_id,
                account_id,
                name,
                skills,
                interests,
                experience,
                availability,
                preferred_role,
                preferred_project_types,
                collaboration_mode,
                location
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            account_id,
            profile["name"],
            profile["skills"],
            profile["interests"],
            profile["experience"],
            int(profile["availability"]),
            profile["preferred_role"],
            profile["preferred_project_types"],
            profile["collaboration_mode"],
            profile["location"]
        ))

        connection.commit()

        profile["user_id"] = user_id

        return user_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Update an existing personal profile
def update_user_profile(account_id, profile):

    connection = get_connection()

    try:

        result = connection.execute("""
            UPDATE user_profiles
            SET
                name = ?,
                skills = ?,
                interests = ?,
                experience = ?,
                availability = ?,
                preferred_role = ?,
                preferred_project_types = ?,
                collaboration_mode = ?,
                location = ?
            WHERE account_id = ?
        """, (
            profile["name"],
            profile["skills"],
            profile["interests"],
            profile["experience"],
            int(profile["availability"]),
            profile["preferred_role"],
            profile["preferred_project_types"],
            profile["collaboration_mode"],
            profile["location"],
            account_id
        ))

        connection.commit()

        return result.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

# ==========================================
# PERSONAL PROJECT MANAGEMENT
# ==========================================

# Create a new project
def save_project(project, owner_id):

    if owner_id is None:
        raise ValueError("An account is required.")

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        last_id = connection.execute("""
            SELECT MAX(CAST(SUBSTR(project_id, 2) AS INTEGER))
            FROM projects
        """).fetchone()[0]

        project_id = f"P{(last_id or 0) + 1:03d}"

        connection.execute("""
            INSERT INTO projects (
                project_id,
                owner_id,
                title,
                description,
                required_skills,
                category,
                required_role,
                required_experience,
                hours_per_week,
                collaboration_mode,
                location
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id,
            owner_id,
            project["title"],
            project["description"],
            project["required_skills"],
            project["category"],
            project["required_role"],
            project["required_experience"],
            int(project["hours_per_week"]),
            project["collaboration_mode"],
            project["location"]
        ))

        connection.commit()

        project["project_id"] = project_id

        return project_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Retrieve projects belonging to an account
def get_my_projects(owner_id):

    connection = get_connection()

    try:

        projects = connection.execute("""
            SELECT *
            FROM projects
            WHERE owner_id = ?
            ORDER BY project_id
        """, (owner_id,)).fetchall()

        return [dict(project) for project in projects]

    finally:
        connection.close()


# Update a personal project
def update_project(project_id, owner_id, project):

    connection = get_connection()

    try:

        result = connection.execute("""
            UPDATE projects
            SET
                title = ?,
                description = ?,
                required_skills = ?,
                category = ?,
                required_role = ?,
                required_experience = ?,
                hours_per_week = ?,
                collaboration_mode = ?,
                location = ?
            WHERE project_id = ?
            AND owner_id = ?
        """, (
            project["title"],
            project["description"],
            project["required_skills"],
            project["category"],
            project["required_role"],
            project["required_experience"],
            int(project["hours_per_week"]),
            project["collaboration_mode"],
            project["location"],
            project_id,
            owner_id
        ))

        connection.commit()

        return result.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Delete a personal project
def delete_project(project_id, owner_id):

    connection = get_connection()

    try:

        result = connection.execute("""
            DELETE FROM projects
            WHERE project_id = ?
            AND owner_id = ?
        """, (
            project_id,
            owner_id
        ))

        connection.commit()

        return result.rowcount > 0

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
# Run database setup
if __name__ == "__main__":
    initialize_database()
    print("Database tables created successfully.")

    import_csv_data()
    print("CSV data imported successfully.")

    show_database_summary()