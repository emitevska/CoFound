import streamlit as st
import pandas as pd
import math
import sqlite3
import importlib.util

from pathlib import Path
from html import escape

import database
import auth

# Load the local matching engine directly from source.
matching_path = Path(__file__).resolve().with_name("matching.py")

matching_spec = importlib.util.spec_from_file_location(
    "cofound_matching_engine",
    matching_path
)

matching = importlib.util.module_from_spec(matching_spec)

source = matching_path.read_text(encoding="utf-8-sig")

exec(
    compile(source, str(matching_path), "exec"),
    matching.__dict__
)

# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CoFound | Connect. Collaborate. Create.",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

CSS_FILE = ASSETS_DIR / "styles.css"
LOGO_FILE = ASSETS_DIR / "logo.svg"


# ==========================================
# 2. LOAD EXTERNAL STYLESHEET
# ==========================================

def load_css():
    with open(CSS_FILE, encoding="utf-8") as file:
        st.html(f"<style>{file.read()}</style>")


load_css()

# ==========================================
# USER AUTHENTICATION
# ==========================================

database.initialize_database()

if "account" not in st.session_state:
    st.session_state.account = None


def authentication_page():

    left, center, right = st.columns([1, 2, 1])

    with center:

        st.image(str(LOGO_FILE), width=230)

        st.title("Welcome to CoFound")

        st.caption(
            "Connect with talented people and "
            "bring your ideas to life."
        )

        login_tab, register_tab = st.tabs([
            "Log in",
            "Create account"
        ])

        # LOGIN

        with login_tab:

            with st.form("login_form"):

                email = st.text_input(
                    "Email address",
                    key="login_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="login_password"
                )

                submitted = st.form_submit_button(
                    "Log in",
                    type="primary",
                    width="stretch"
                )

                if submitted:

                    try:

                        account = auth.login_user(
                            email,
                            password
                        )

                        if account is not None:

                            st.session_state.account = account
                            st.session_state.page = "Overview"

                            st.rerun()

                        else:

                            st.error(
                                "Incorrect email or password."
                            )

                    except sqlite3.Error:

                        st.error(
                            "Unable to log in. Please try again."
                        )

        # REGISTRATION

        with register_tab:

            with st.form("registration_form"):

                email = st.text_input(
                    "Email address",
                    key="register_email"
                )

                password = st.text_input(
                    "Password",
                    type="password",
                    key="register_password"
                )

                confirm_password = st.text_input(
                    "Confirm password",
                    type="password",
                    key="confirm_password"
                )

                st.caption(
                    "Your password must contain "
                    "at least 8 characters."
                )

                submitted = st.form_submit_button(
                    "Create account",
                    type="primary",
                    width="stretch"
                )

                if submitted:

                    if password != confirm_password:

                        st.error("Passwords do not match.")

                    else:

                        try:

                            success, message = auth.register_user(
                                email,
                                password
                            )

                            if success:

                                st.success(
                                    "Account created successfully. "
                                    "You can now log in."
                                )

                            else:

                                st.error(message)

                        except sqlite3.Error:

                            st.error(
                                "Unable to create account. "
                                "Please try again."
                            )


if st.session_state.account is None:

    authentication_page()

    st.stop()
# ==========================================
# 3. LOAD AND REFRESH DATA FROM SQLITE
# ==========================================

database.initialize_database()

users = database.load_users()
projects = database.load_projects()


# ==========================================
# 4. AVAILABLE OPTIONS
# ==========================================

ROLES = [
    "AI Developer",
    "Frontend Developer",
    "Backend Developer",
    "Mobile Developer",
    "UI/UX Designer",
    "Data Scientist",
    "Cybersecurity / DevOps"
]

EXPERIENCE_LEVELS = [
    "Beginner",
    "Intermediate",
    "Advanced"
]

EXPERIENCE_LABELS = {
    "Beginner": "0–1 years",
    "Intermediate": "2–4 years",
    "Advanced": "5+ years",
    "All levels": "All experience ranges"
}

MINIMUM_EXPERIENCE = {
    "Beginner": "0 years",
    "Intermediate": "2 years",
    "Advanced": "5 years"
}


def experience_label(value):
    return EXPERIENCE_LABELS.get(value, value)


def minimum_experience_label(value):
    return MINIMUM_EXPERIENCE.get(value, value)


COLLABORATION_MODES = [
    "Remote",
    "Hybrid",
    "On-site"
]

CATEGORIES = [
    "AI",
    "Education",
    "Education & AI",
    "Web Development",
    "Mobile Apps",
    "Design",
    "Data Science",
    "Cybersecurity",
    "Cloud Computing",
    "Health & Fitness",
    "Health Tech",
    "Travel",
    "Business",
    "E-commerce",
    "Finance",
    "Technology",
    "Automation",
    "Databases",
    "Other"
]

LOCATIONS = [
    "Tetovo",
    "Skopje",
    "Bitola",
    "Ohrid",
    "Gostivar",
    "Kumanovo",
    "Prilep",
    "Struga",
    "Other"
]

PROJECT_ICONS = {
    "AI": "✦",
    "Education & AI": "✦",
    "Education": "▤",
    "Web Development": "⌘",
    "Mobile Apps": "▣",
    "Design": "◇",
    "Data Science": "▥",
    "Cybersecurity": "⬡",
    "Cloud Computing": "☁",
    "Health & Fitness": "♡",
    "Health Tech": "♡",
    "Travel": "◎",
    "Business": "▦",
    "E-commerce": "▣",
    "Finance": "↗"
}

# Collect available skills.

available_skills = set()

for value in users["skills"].dropna():
    available_skills.update(
        skill.strip()
        for skill in str(value).split(",")
        if skill.strip()
    )

for value in projects["required_skills"].dropna():
    available_skills.update(
        skill.strip()
        for skill in str(value).split(",")
        if skill.strip()
    )

SKILLS = sorted(available_skills, key=str.lower)


# ==========================================
# 5. SESSION STATE
# ==========================================

if "page" not in st.session_state:
    st.session_state.page = "Overview"

if "selected_project" not in st.session_state:
    st.session_state.selected_project = None

if "recommendation_project" not in st.session_state:
    st.session_state.recommendation_project = None


def navigate(page):
    st.session_state.page = page


def open_matching(project_id):
    st.session_state.selected_project = project_id
    st.session_state.recommendation_project = None
    st.session_state.page = "AI Matching"

    st.session_state.pop("matching_selector", None)


# ==========================================
# 6. GENERAL HELPER FUNCTIONS
# ==========================================

def safe(value):
    if pd.isna(value):
        return ""

    return escape(str(value))


def get_initials(name):
    words = str(name).strip().split()

    if not words:
        return "?"

    return "".join(
        word[0].upper()
        for word in words[:2]
    )


def combine_skills(selected, custom):
    result = {}

    for skill in selected:
        skill = skill.strip()

        if skill:
            result[skill.lower()] = skill

    for skill in custom.split(","):
        skill = skill.strip()

        if skill:
            result[skill.lower()] = skill

    return ", ".join(result.values())


# Save profiles directly to SQLite.

def save_user(profile):
    return database.save_user(
        profile,
        st.session_state.account["account_id"]
    )


# Save projects directly to SQLite.

def save_project(project):
    return database.save_project(
        project,
        st.session_state.account["account_id"]
    )


# ==========================================
# 7. REUSABLE DESIGN COMPONENTS
# ==========================================

def render_html(content):
    st.html(content)


def page_header(section, title, description):
    render_html(f"""
    <div class="page-eyebrow">
        WORKSPACE / {safe(section)}
    </div>

    <h1>{safe(title)}</h1>

    <div class="page-description">
        {safe(description)}
    </div>
    """)


def skill_tags(skills, style=""):
    if pd.isna(skills):
        return ""

    items = [
        item.strip()
        for item in str(skills).split(",")
        if item.strip()
    ]

    tags = "".join(
        f'<span class="skill-tag {style}">'
        f'{safe(item)}</span>'
        for item in items
    )

    return f'<div class="skill-list">{tags}</div>'


def stat_card(icon, value, label):
    render_html(f"""
    <div class="stat-card">

        <div class="stat-icon">
            {icon}
        </div>

        <div class="stat-value">
            {safe(value)}
        </div>

        <div class="stat-label">
            {safe(label)}
        </div>

    </div>
    """)


def project_card(project):
    icon = PROJECT_ICONS.get(
        project["category"],
        "◇"
    )

    experience = minimum_experience_label(
        project["required_experience"]
    )

    render_html(f"""
    <div class="project-card">

        <div class="project-header">

            <div class="project-icon">
                {icon}
            </div>

            <div>

                <div class="project-title">
                    {safe(project["title"])}
                </div>

                <div class="project-category">
                    {safe(project["category"])}
                    · {safe(project["project_id"])}
                </div>

            </div>

        </div>

        <div class="project-description">
            {safe(project["description"])}
        </div>

        {skill_tags(project["required_skills"])}

        <div class="project-meta">

            <b>Role:</b>
            {safe(project["required_role"])}<br>

            <b>Minimum experience:</b>
            {safe(experience)}<br>

            <b>Commitment:</b>
            {safe(project["hours_per_week"])} hours/week<br>

            <b>Collaboration:</b>
            {safe(project["collaboration_mode"])}<br>

            <b>Location:</b>
            {safe(project["location"])}

        </div>

    </div>
    """)


def profile_card(user):
    initials = get_initials(user["name"])

    experience = experience_label(
        user["experience"]
    )

    render_html(f"""
    <div class="profile-card">

        <div class="profile-header">

            <div class="avatar">
                {safe(initials)}
            </div>

            <div>

                <div class="profile-name">
                    {safe(user["name"])}
                </div>

                <div class="profile-role">
                    {safe(user["preferred_role"])}
                </div>

            </div>

        </div>

        {skill_tags(user["skills"])}

        <div class="profile-meta">

            <b>Experience:</b>
            {safe(experience)}<br>

            <b>Availability:</b>
            {safe(user["availability"])} hours/week<br>

            <b>Collaboration:</b>
            {safe(user["collaboration_mode"])}<br>

            <b>Location:</b>
            {safe(user["location"])}

        </div>

    </div>
    """)


def empty_state(title, description):
    render_html(f"""
    <div class="empty-state">

        <div class="empty-icon">
            ◎
        </div>

        <div class="empty-title">
            {safe(title)}
        </div>

        <div class="empty-description">
            {safe(description)}
        </div>

    </div>
    """)


def recommendation_card(candidate, rank, required_skills):
    score = max(
        0.0,
        min(100.0, float(candidate["match_score"]))
    )

    experience = experience_label(
        candidate["experience"]
    )

    candidate_skills = matching.split_items(
        candidate["skills"]
    )

    matched_skills = sorted(
        candidate_skills & required_skills
    )

    missing_skills = sorted(
        required_skills - candidate_skills
    )

    matched_html = skill_tags(
        ", ".join(matched_skills),
        "matched"
    )

    if missing_skills:
        missing_html = skill_tags(
            ", ".join(missing_skills),
            "missing"
        )
    else:
        missing_html = """
        <div class="profile-meta">
            No missing required skills
        </div>
        """

    render_html(f"""
    <div class="recommendation-card">

        <div class="recommendation-header">

            <span class="rank-label">
                #{rank} RECOMMENDATION
            </span>

            <div class="score-ring"
                 style="--score: {score};">

                <div class="score-inner">

                    <div class="score-number">
                        {score:.1f}
                    </div>

                    <div class="score-caption">
                        MATCH / 100
                    </div>

                </div>

            </div>

        </div>

        <div class="profile-header">

            <div class="avatar">
                {safe(get_initials(candidate["name"]))}
            </div>

            <div>

                <div class="profile-name">
                    {safe(candidate["name"])}
                </div>

                <div class="profile-role">
                    {safe(candidate["preferred_role"])}
                </div>

            </div>

        </div>

        <div class="profile-meta">

            <b>Experience:</b>
            {safe(experience)}<br>

            <b>Availability:</b>
            {safe(candidate["availability"])} hours/week<br>

            <b>Collaboration:</b>
            {safe(candidate["collaboration_mode"])}<br>

            <b>Location:</b>
            {safe(candidate["location"])}

        </div>

        <div class="profile-meta"
             style="margin-top: 15px;">

            <b>Matching skills</b>

        </div>

        {matched_html}

        <div class="profile-meta">
            <b>Missing project skills</b>
        </div>

        {missing_html}

        <div class="eligible-label">
            ✓ Meets mandatory requirements
        </div>

    </div>
    """)


# ==========================================
# 8. SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.image(
        str(LOGO_FILE),
        width="stretch"
    )

    render_html("""
    <div class="sidebar-section">
        WORKSPACE
    </div>
    """)

    navigation_items = [
    ("Overview", ":material/dashboard:"),
    ("My Profile", ":material/person:"),
    ("Community", ":material/group:"),
    ("Projects", ":material/folder_open:"),
    ("My Projects", ":material/work:"),
    ("AI Matching", ":material/auto_awesome:"),
    ("About CoFound", ":material/info:")
]

    for page_name, icon in navigation_items:
        active = st.session_state.page == page_name

        st.button(
            page_name,
            icon=icon,
            key=f"nav_{page_name}",
            type="primary" if active else "secondary",
            width="stretch",
            on_click=navigate,
            args=(page_name,)
        )

with st.sidebar:

    st.divider()

    st.caption("SIGNED IN AS")

    st.write(
        st.session_state.account["email"]
    )

    if st.button(
        "Log out",
        icon=":material/logout:",
        width="stretch"
    ):

        st.session_state.clear()

        st.rerun()

page = st.session_state.page

if "success_message" in st.session_state:
    st.success(
        st.session_state.pop("success_message")
    )


# ==========================================
# 9. OVERVIEW PAGE
# ==========================================

if page == "Overview":

    render_html("""
    <div class="page-eyebrow">
        WORKSPACE / OVERVIEW
    </div>

    <div class="hero">

        <div class="eyebrow">
            CONNECT. COLLABORATE. CREATE.
        </div>

        <h1>
            Great projects start with
            <span class="hero-highlight">
                great people.
            </span>
        </h1>

        <p>
            Find collaborators who share your interests,
            complement your skills and bring your ideas
            to life. Powered by intelligent AI matching.
        </p>

    </div>
    """)

    col1, col2, col3 = st.columns([1, 1, 2])

    with col1:
        st.button(
            "Find collaborators",
            icon=":material/auto_awesome:",
            type="primary",
            width="stretch",
            on_click=navigate,
            args=("AI Matching",)
        )

    with col2:
        st.button(
            "Explore projects",
            icon=":material/arrow_forward:",
            width="stretch",
            on_click=navigate,
            args=("Projects",)
        )

    st.write("")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        stat_card(
            "♙",
            len(users),
            "Collaborator profiles"
        )

    with col2:
        stat_card(
            "▦",
            len(projects),
            "Available projects"
        )

    with col3:
        stat_card(
            "◇",
            users["preferred_role"].nunique(),
            "Professional roles"
        )

    with col4:
        stat_card(
            "✦",
            f"{len(users) * len(projects):,}",
            "Possible combinations"
        )

    st.divider()

    left, right = st.columns([4, 1])

    with left:
        st.header("Featured projects")

        st.caption(
            "Explore opportunities and discover "
            "your next collaboration."
        )

    with right:
        st.button(
            "View all projects",
            width="stretch",
            on_click=navigate,
            args=("Projects",)
        )

    columns = st.columns(3)

    for i, (_, project) in enumerate(
        projects.head(3).iterrows()
    ):
        with columns[i]:
            project_card(project)

            st.button(
                "Find collaborators",
                key=f"featured_{project['project_id']}",
                width="stretch",
                on_click=open_matching,
                args=(project["project_id"],)
            )

    st.divider()

    st.header("How CoFound works")

    columns = st.columns(3)

    steps = [
        (
            "01",
            "Create your profile",
            "Add your skills, experience, interests "
            "and collaboration preferences."
        ),
        (
            "02",
            "Post a project",
            "Describe your idea and define the "
            "requirements for your ideal collaborator."
        ),
        (
            "03",
            "Discover your matches",
            "Our AI ranks suitable candidates "
            "and explains their compatibility."
        )
    ]

    for i, (number, title, description) in enumerate(steps):
        with columns[i]:
            render_html(f"""
            <div class="content-card">

                <div class="stat-icon">
                    {number}
                </div>

                <div class="section-title">
                    {title}
                </div>

                <div class="section-description">
                    {description}
                </div>

            </div>
            """)

    st.divider()

    st.header("Community insights")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("Professional roles")

            st.bar_chart(
                users["preferred_role"].value_counts(),
                color="#6D4AFF",
                horizontal=True
            )

    with col2:
        with st.container(border=True):
            st.subheader("Years of experience")

            experience_counts = (
                users["experience"]
                .map(experience_label)
                .value_counts()
                .reindex(
                    [
                        "0–1 years",
                        "2–4 years",
                        "5+ years"
                    ],
                    fill_value=0
                )
            )

            st.bar_chart(
                experience_counts,
                color="#A78BFA"
            )

    st.caption(
        "The initial CoFound community consists of "
        "synthetic demonstration profiles."
    )

# ==========================================
# MY PROFILE PAGE
# ==========================================

elif page == "My Profile":

    account_id = st.session_state.account["account_id"]

    existing_profile = database.get_user_profile(
        account_id
    )

    page_header(
        "My Profile",
        "Your collaborator profile",
        "Manage your skills, experience and "
        "collaboration preferences."
    )

    profile = existing_profile or {}

    if existing_profile:

        profile_card(existing_profile)

        st.divider()

        st.subheader("Edit your profile")

    else:

        st.info(
            "Create your personal profile to become "
            "available for AI recommendations."
        )

    def selected_index(options, value):

        return options.index(value) if value in options else 0

    def profile_items(field):

        return [
            item.strip()
            for item in str(profile.get(field) or "").split(",")
            if item.strip()
        ]

    profile_skills = profile_items("skills")

    skill_options = sorted(
        set(SKILLS + profile_skills),
        key=str.lower
    )

    interest_options = list(dict.fromkeys(
        CATEGORIES + profile_items("interests")
    ))

    preferred_options = list(dict.fromkeys(
        CATEGORIES + profile_items("preferred_project_types")
    ))

    with st.form("personal_profile_form"):

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### Personal information")

            name = st.text_input(
                "Display name *",
                value=profile.get("name") or "",
                max_chars=80
            )

            role = st.selectbox(
                "Preferred role *",
                ROLES,
                index=selected_index(
                    ROLES,
                    profile.get("preferred_role")
                )
            )

            experience = st.selectbox(
                "Years of experience *",
                EXPERIENCE_LEVELS,
                index=selected_index(
                    EXPERIENCE_LEVELS,
                    profile.get("experience")
                ),
                format_func=experience_label
            )

            location = st.selectbox(
                "Location",
                LOCATIONS,
                index=selected_index(
                    LOCATIONS,
                    profile.get("location")
                )
            )

            availability = st.number_input(
                "Available hours per week *",
                min_value=1,
                max_value=60,
                value=int(
                    profile.get("availability") or 10
                )
            )

        with col2:

            st.markdown("### Skills and preferences")

            selected_skills = st.multiselect(
                "Your skills *",
                skill_options,
                default=profile_skills
            )

            custom_skills = st.text_input(
                "Additional skills",
                placeholder="Separate skills with commas",
                max_chars=300
            )

            interests = st.multiselect(
                "Your interests *",
                interest_options,
                default=profile_items("interests")
            )

            preferred_types = st.multiselect(
                "Preferred project categories *",
                preferred_options,
                default=profile_items(
                    "preferred_project_types"
                )
            )

            collaboration = st.selectbox(
                "Collaboration preference",
                COLLABORATION_MODES,
                index=selected_index(
                    COLLABORATION_MODES,
                    profile.get("collaboration_mode")
                )
            )

        submitted = st.form_submit_button(
            "Save changes" if existing_profile
            else "Create profile",
            type="primary",
            icon=":material/save:"
        )

        if submitted:

            skills = combine_skills(
                selected_skills,
                custom_skills
            )

            if not name.strip():

                st.error("Please enter your display name.")

            elif not skills:

                st.error("Please enter at least one skill.")

            elif not interests:

                st.error("Please select at least one interest.")

            elif not preferred_types:

                st.error(
                    "Please select at least one "
                    "preferred project category."
                )

            else:

                updated_profile = {
                    "name": name.strip(),
                    "skills": skills,
                    "interests": ", ".join(interests),
                    "experience": experience,
                    "availability": int(availability),
                    "preferred_role": role,
                    "preferred_project_types": ", ".join(
                        preferred_types
                    ),
                    "collaboration_mode": collaboration,
                    "location": location
                }

                try:

                    if existing_profile:

                        updated = database.update_user_profile(
                            account_id,
                            updated_profile
                        )

                        if not updated:
                            raise ValueError(
                                "Profile could not be found."
                            )

                        message = (
                            "Your profile was updated successfully."
                        )

                    else:

                        database.save_user(
                            updated_profile,
                            account_id
                        )

                        message = (
                            "Your profile was created successfully."
                        )

                    st.session_state.success_message = message

                    st.rerun()

                except (sqlite3.Error, ValueError) as error:

                    st.error(
                        f"Unable to save profile: {error}"
                    )

# ==========================================
# 10. COMMUNITY PAGE
# ==========================================

elif page == "Community":

    page_header(
        "Community",
        "Discover talented collaborators",
        "Explore the community and find "
        "people who complement your skills."
    )

    browse_tab = st.container()

    # --------------------------------------
    # BROWSE PROFILES
    # --------------------------------------

    with browse_tab:

        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            search = st.text_input(
                "Search collaborators",
                placeholder="Search by name or skill..."
            )

        with col2:
            selected_role = st.selectbox(
                "Professional role",
                ["All roles"] + ROLES
            )

        with col3:
            selected_experience = st.selectbox(
                "Years of experience",
                ["All levels"] + EXPERIENCE_LEVELS,
                format_func=experience_label
            )

        filtered_users = users.copy()

        if search.strip():
            filtered_users = filtered_users[
                filtered_users["name"].str.contains(
                    search.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
                |
                filtered_users["skills"].str.contains(
                    search.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if selected_role != "All roles":
            filtered_users = filtered_users[
                filtered_users["preferred_role"]
                == selected_role
            ]

        if selected_experience != "All levels":
            filtered_users = filtered_users[
                filtered_users["experience"]
                == selected_experience
            ]

        st.caption(
            f"{len(filtered_users)} collaborators found"
        )

        if filtered_users.empty:
            empty_state(
                "No collaborators found",
                "Try another search or change your filters."
            )

        else:
            profiles_per_page = 12

            total_pages = max(
                1,
                math.ceil(
                    len(filtered_users) / profiles_per_page
                )
            )

            current_page = st.selectbox(
                "Page",
                list(range(1, total_pages + 1)),
                format_func=lambda number: (
                    f"Page {number} of {total_pages}"
                ),
                key=(
                    f"community_page_{search}_"
                    f"{selected_role}_{selected_experience}"
                )
            )

            start = (
                current_page - 1
            ) * profiles_per_page

            end = start + profiles_per_page

            visible_users = filtered_users.iloc[
                start:end
            ]

            columns = st.columns(3)

            for i, (_, user) in enumerate(
                visible_users.iterrows()
            ):
                with columns[i % 3]:
                    profile_card(user)
                    st.write("")


# ==========================================
# 11. PROJECTS PAGE
# ==========================================

elif page == "Projects":

    page_header(
        "Projects",
        "Explore new opportunities",
        "Discover exciting projects or share your "
        "own idea with the CoFound community."
    )

    browse_tab, create_tab = st.tabs([
        "Explore projects",
        "Post a project"
    ])

    # --------------------------------------
    # BROWSE PROJECTS
    # --------------------------------------

    with browse_tab:

        col1, col2 = st.columns([2, 1])

        with col1:
            search = st.text_input(
                "Search projects",
                placeholder="Search by title or description..."
            )

        with col2:
            category_filter = st.selectbox(
                "Category",
                ["All categories"] + sorted(
                    projects["category"]
                    .dropna()
                    .unique()
                    .tolist()
                )
            )

        filtered_projects = projects.copy()

        if search.strip():
            filtered_projects = filtered_projects[
                filtered_projects["title"].str.contains(
                    search.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
                |
                filtered_projects["description"].str.contains(
                    search.strip(),
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        if category_filter != "All categories":
            filtered_projects = filtered_projects[
                filtered_projects["category"]
                == category_filter
            ]

        st.caption(
            f"{len(filtered_projects)} projects found"
        )

        if filtered_projects.empty:
            empty_state(
                "No projects found",
                "Try another search or choose "
                "a different category."
            )

        else:
            columns = st.columns(3)

            for i, (_, project) in enumerate(
                filtered_projects.iterrows()
            ):
                with columns[i % 3]:

                    project_card(project)

                    st.button(
                        "Find collaborators",
                        key=f"project_{project['project_id']}",
                        width="stretch",
                        on_click=open_matching,
                        args=(project["project_id"],)
                    )

                    st.write("")

    # --------------------------------------
    # POST A PROJECT
    # --------------------------------------

    with create_tab:

        st.subheader("Bring your next idea to life")

        st.caption(
            "Define your project requirements "
            "to discover compatible collaborators."
        )

        with st.form("create_project_form"):

            title = st.text_input(
                "Project title *",
                max_chars=100
            )

            description = st.text_area(
                "Project description *",
                placeholder=(
                    "What is your project about? "
                    "What would you like to achieve?"
                ),
                max_chars=1500,
                height=130
            )

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("### Project requirements")

                category = st.selectbox(
                    "Project category *",
                    CATEGORIES
                )

                required_role = st.selectbox(
                    "Required professional role *",
                    ROLES
                )

                required_experience = st.selectbox(
                    "Minimum years of experience *",
                    EXPERIENCE_LEVELS,
                    format_func=minimum_experience_label,
                    help=(
                        "Select the minimum experience "
                        "required for your project."
                    )
                )

                required_hours = st.number_input(
                    "Required hours per week *",
                    min_value=1,
                    max_value=60,
                    value=10
                )

            with col2:

                st.markdown("### Skills and collaboration")

                selected_skills = st.multiselect(
                    "Required skills *",
                    SKILLS
                )

                custom_skills = st.text_input(
                    "Additional required skills",
                    placeholder="Separate skills with commas",
                    max_chars=300
                )

                collaboration = st.selectbox(
                    "Collaboration mode",
                    COLLABORATION_MODES
                )

                location = st.selectbox(
                    "Project location",
                    LOCATIONS
                )

            submitted = st.form_submit_button(
                "Publish project",
                type="primary",
                icon=":material/add_circle:"
            )

            if submitted:

                required_skills = combine_skills(
                    selected_skills,
                    custom_skills
                )

                if not title.strip():
                    st.error(
                        "Please enter a project title."
                    )

                elif len(description.strip()) < 10:
                    st.error(
                        "Please provide a description "
                        "of at least 10 characters."
                    )

                elif not required_skills:
                    st.error(
                        "Please enter at least one "
                        "required skill."
                    )

                else:

                    project = {
                        "title": title.strip(),
                        "description": description.strip(),
                        "required_skills": required_skills,
                        "category": category,
                        "required_role": required_role,
                        "required_experience": (
                            required_experience
                        ),
                        "hours_per_week": int(required_hours),
                        "collaboration_mode": collaboration,
                        "location": location
                    }

                    try:
                        save_project(project)

                        st.session_state.success_message = (
                            "Your project was published successfully. "
                            "You can now find AI collaborators."
                        )

                        open_matching(
                            project["project_id"]
                        )

                        st.rerun()

                    except (OSError, sqlite3.Error) as error:
                        st.error(
                            f"Unable to save project: {error}"
                        )


# ==========================================
# MY PROJECTS PAGE
# ==========================================

elif page == "My Projects":

    account_id = st.session_state.account["account_id"]

    page_header(
        "My Projects",
        "Manage your projects",
        "View, edit and manage your projects "
        "and discover suitable collaborators."
    )

    my_projects = database.get_my_projects(account_id)

    col1, col2 = st.columns([3, 1])

    with col1:

        st.subheader("Your projects")

        st.caption(
            f"{len(my_projects)} personal project(s)"
        )

    with col2:

        st.button(
            "Create new project",
            icon=":material/add_circle:",
            type="primary",
            width="stretch",
            on_click=navigate,
            args=("Projects",)
        )

    if not my_projects:

        empty_state(
            "No personal projects yet",
            "Open Projects and select Post a project "
            "to publish your first idea."
        )

    else:

        project_options = {
            project["project_id"]: project
            for project in my_projects
        }

        selected_id = st.selectbox(
            "Select a project to manage",
            options=list(project_options.keys()),
            format_func=lambda project_id: (
                project_options[project_id]["title"]
                + " — " + project_id
            ),
            key="my_project_selector"
        )

        selected = project_options[selected_id]

        project_card(selected)

        st.write("")

        st.button(
            "Find collaborators",
            icon=":material/auto_awesome:",
            type="primary",
            width="stretch",
            key=f"my_match_{selected_id}",
            on_click=open_matching,
            args=(selected_id,)
        )

        st.divider()

        edit_tab, delete_tab = st.tabs([
            "Edit project",
            "Delete project"
        ])

        # --------------------------------------
        # EDIT PROJECT
        # --------------------------------------

        with edit_tab:

            st.subheader("Edit project details")

            def project_index(options, value):

                return (
                    options.index(value)
                    if value in options
                    else 0
                )

            existing_skills = [
                skill.strip()
                for skill in selected["required_skills"].split(",")
                if skill.strip()
            ]

            skill_options = sorted(
                set(SKILLS + existing_skills),
                key=str.lower
            )

            with st.form(f"edit_project_{selected_id}"):

                title = st.text_input(
                    "Project title *",
                    value=selected["title"],
                    max_chars=100
                )

                description = st.text_area(
                    "Project description *",
                    value=selected["description"],
                    max_chars=1500,
                    height=130
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.markdown("### Project requirements")

                    category = st.selectbox(
                        "Project category *",
                        CATEGORIES,
                        index=project_index(
                            CATEGORIES,
                            selected["category"]
                        )
                    )

                    required_role = st.selectbox(
                        "Required professional role *",
                        ROLES,
                        index=project_index(
                            ROLES,
                            selected["required_role"]
                        )
                    )

                    required_experience = st.selectbox(
                        "Minimum years of experience *",
                        EXPERIENCE_LEVELS,
                        index=project_index(
                            EXPERIENCE_LEVELS,
                            selected["required_experience"]
                        ),
                        format_func=minimum_experience_label
                    )

                    required_hours = st.number_input(
                        "Required hours per week *",
                        min_value=1,
                        max_value=60,
                        value=int(
                            selected["hours_per_week"]
                        )
                    )

                with col2:

                    st.markdown("### Skills and collaboration")

                    selected_skills = st.multiselect(
                        "Required skills *",
                        skill_options,
                        default=existing_skills
                    )

                    custom_skills = st.text_input(
                        "Additional required skills",
                        placeholder="Separate skills with commas",
                        max_chars=300
                    )

                    collaboration = st.selectbox(
                        "Collaboration mode",
                        COLLABORATION_MODES,
                        index=project_index(
                            COLLABORATION_MODES,
                            selected["collaboration_mode"]
                        )
                    )

                    location = st.selectbox(
                        "Project location",
                        LOCATIONS,
                        index=project_index(
                            LOCATIONS,
                            selected["location"]
                        )
                    )

                submitted = st.form_submit_button(
                    "Save changes",
                    type="primary",
                    icon=":material/save:"
                )

                if submitted:

                    required_skills = combine_skills(
                        selected_skills,
                        custom_skills
                    )

                    if not title.strip():

                        st.error(
                            "Please enter a project title."
                        )

                    elif len(description.strip()) < 10:

                        st.error(
                            "Please provide a description "
                            "of at least 10 characters."
                        )

                    elif not required_skills:

                        st.error(
                            "Please enter at least one "
                            "required skill."
                        )

                    else:

                        updated_project = {
                            "title": title.strip(),
                            "description": description.strip(),
                            "required_skills": required_skills,
                            "category": category,
                            "required_role": required_role,
                            "required_experience": required_experience,
                            "hours_per_week": int(required_hours),
                            "collaboration_mode": collaboration,
                            "location": location
                        }

                        try:

                            updated = database.update_project(
                                selected_id,
                                account_id,
                                updated_project
                            )

                            if not updated:

                                st.error(
                                    "Project could not be updated."
                                )

                            else:

                                st.session_state.recommendation_project = None

                                st.session_state.success_message = (
                                    "Your project was updated successfully."
                                )

                                st.rerun()

                        except (sqlite3.Error, ValueError) as error:

                            st.error(
                                f"Unable to update project: {error}"
                            )

        # --------------------------------------
        # DELETE PROJECT
        # --------------------------------------

        with delete_tab:

            st.subheader("Delete project")

            st.warning(
                "Deleting this project is permanent. "
                "This action cannot be undone."
            )

            confirmed = st.checkbox(
                f'I confirm that I want to delete "{selected["title"]}".',
                key=f"confirm_delete_{selected_id}"
            )

            if st.button(
                "Delete permanently",
                icon=":material/delete:",
                disabled=not confirmed,
                key=f"delete_{selected_id}"
            ):

                try:

                    deleted = database.delete_project(
                        selected_id,
                        account_id
                    )

                    if deleted:

                        st.session_state.selected_project = None

                        st.session_state.recommendation_project = None

                        st.session_state.pop(
                            "matching_selector",
                            None
                        )

                        st.session_state.success_message = (
                            "Your project was deleted successfully."
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Project could not be deleted."
                        )

                except sqlite3.Error as error:

                    st.error(
                        f"Unable to delete project: {error}"
                    )
# ==========================================
# 12. AI MATCHING PAGE
# ==========================================

elif page == "AI Matching":

    page_header(
        "AI Matching",
        "Find your next collaborator",
        "Discover the right people for your project "
        "with intelligent, explainable AI matching."
    )

    if projects.empty:

        empty_state(
            "No projects available",
            "Create a project before searching "
            "for collaborators."
        )

    else:

        project_options = {
            row["project_id"]: (
                f'{row["title"]} — {row["category"]}'
            )
            for _, row in projects.iterrows()
        }

        project_ids = list(project_options.keys())

        previous_selection = (
            st.session_state.selected_project
        )

        default_index = 0

        if previous_selection in project_ids:
            default_index = project_ids.index(
                previous_selection
            )

        selected_project_id = st.selectbox(
            "Select your project",
            options=project_ids,
            index=default_index,
            format_func=lambda project_id: (
                project_options[project_id]
            ),
            key="matching_selector"
        )

        st.session_state.selected_project = (
            selected_project_id
        )

        selected_project = projects[
            projects["project_id"] == selected_project_id
        ].iloc[0]

        st.subheader("Selected project")

        project_card(selected_project)

        required_skill_set = matching.split_items(
            selected_project["required_skills"]
        )

        minimum_skills = min(
            2,
            len(required_skill_set)
        )

        minimum_experience = minimum_experience_label(
            selected_project["required_experience"]
        )

        render_html(f"""
        <div class="requirement-box">

            <b>Mandatory matching requirements</b><br>

            ✓ At least {minimum_skills}
            matching required skill(s)<br>

            ✓ Minimum {safe(minimum_experience)}
            of experience<br>

            ✓ At least
            {safe(selected_project["hours_per_week"])}
            available hours per week

        </div>
        """)

        if st.button(
            "Find AI collaborators",
            type="primary",
            icon=":material/auto_awesome:"
        ):
            st.session_state.recommendation_project = (
                selected_project_id
            )

        if (
            st.session_state.recommendation_project
            == selected_project_id
        ):

            try:

                with st.spinner(
                    "Analyzing candidate compatibility..."
                ):

                    # Pass SQLite data directly to the AI model.
                    # No shared global datasets are modified.

                    recommendations = (
                        matching.recommend_collaborators(
                            selected_project_id,
                            top_n=3,
                            verbose=False,
                            mandatory_filters=True,
                            user_data=users,
                            project_data=projects
                        )
                    )

            except (ValueError, KeyError) as error:

                st.error(
                    f"Unable to generate recommendations: "
                    f"{error}"
                )

                recommendations = None

            if recommendations is not None:

                st.divider()

                st.header("Recommended collaborators")

                if recommendations.empty:

                    empty_state(
                        "No suitable collaborators found",
                        "None of the current profiles satisfy "
                        "all mandatory project requirements. "
                        "Review the requirements or wait "
                        "for additional profiles."
                    )

                else:

                    st.caption(
                        f"Showing {len(recommendations)} "
                        "eligible recommendation(s), "
                        "ranked by compatibility."
                    )

                    if len(recommendations) < 3:
                        st.info(
                            "Fewer than three candidates "
                            "meet all mandatory requirements."
                        )

                    columns = st.columns(
                        len(recommendations)
                    )

                    for i, (_, candidate) in enumerate(
                        recommendations.iterrows()
                    ):

                        with columns[i]:

                            recommendation_card(
                                candidate,
                                i + 1,
                                required_skill_set
                            )

                            with st.expander(
                                "View match details"
                            ):

                                st.markdown(
                                    "#### Compatibility breakdown"
                                )

                                factors = [
                                    (
                                        "Text similarity",
                                        "text_similarity",
                                        20
                                    ),
                                    (
                                        "Skill compatibility",
                                        "skill_match",
                                        50
                                    ),
                                    (
                                        "Interest compatibility",
                                        "interest_match",
                                        10
                                    ),
                                    (
                                        "Availability",
                                        "availability_match",
                                        0
                                    ),
                                    (
                                        "Role compatibility",
                                        "role_match",
                                        15
                                    ),
                                    (
                                        "Experience compatibility",
                                        "experience_match",
                                        0
                                    ),
                                    (
                                        "Collaboration mode",
                                        "collaboration_match",
                                        5
                                    )
                                ]

                                for label, column, weight in factors:

                                    value = float(
                                        candidate[column]
                                    )

                                    st.write(
                                        f"**{label}:** "
                                        f"{value * 100:.1f}%"
                                    )

                                    st.progress(
                                        max(
                                            0.0,
                                            min(1.0, value)
                                        )
                                    )

                                    st.caption(
                                        f"Scoring weight: {weight}%" if weight
                                        else "Required for eligibility (0% weight)"
                                    )

                                st.divider()

                                st.write(
                                    "**Years of experience:** "
                                    f"{experience_label(candidate['experience'])}"
                                )

                                st.write(
                                    "**Minimum required experience:** "
                                    f"{minimum_experience}"
                                )

                                st.write(
                                    "**All candidate skills:**"
                                )

                                render_html(
                                    skill_tags(
                                        candidate["skills"]
                                    )
                                )

                                st.write(
                                    "**Interests:** "
                                    f"{candidate['interests']}"
                                )

                                st.caption(
                                    "The match score represents "
                                    "weighted compatibility, "
                                    "not the probability of "
                                    "successful collaboration."
                                )

                    st.divider()

                    st.caption(
                        "AI recommendations support human "
                        "decision-making. The project creator "
                        "makes the final collaborator selection."
                    )


# ==========================================
# 13. ABOUT COFOUND PAGE
# ==========================================

elif page == "About CoFound":

    page_header(
        "About CoFound",
        "About CoFound",
        "Discover how our AI matching system works."
    )

    st.header("How the AI works")

    workflow = [
        (
            "01",
            "Input data",
            "Collect project requirements and "
            "collaborator profile information."
        ),
        (
            "02",
            "TF-IDF",
            "Transform textual information into "
            "numerical feature vectors."
        ),
        (
            "03",
            "Cosine similarity",
            "Measure textual similarity between "
            "the project and user profiles."
        ),
        (
            "04",
            "Weighted scoring",
            "Combine five weighted factors "
            "into a final match score."
        ),
        (
            "05",
            "Mandatory filters",
            "Exclude candidates who do not meet "
            "minimum project requirements."
        ),
        (
            "06",
            "Ranked recommendations",
            "Return up to three eligible candidates "
            "with the highest compatibility scores."
        )
    ]

    columns = st.columns(3)

    for i, (number, title, description) in enumerate(
        workflow
    ):

        with columns[i % 3]:

            render_html(f"""
            <div class="content-card">

                <div class="stat-icon">
                    {number}
                </div>

                <div class="section-title">
                    {title}
                </div>

                <div class="section-description">
                    {description}
                </div>

            </div>
            """)

    st.divider()

    st.header("Mandatory eligibility requirements")

    filters = [
        (
            "◇",
            "Required skills",
            "At least two matching required skills, "
            "or one when the project requires only one."
        ),
        (
            "↗",
            "Years of experience",
            "Candidates must meet or exceed "
            "the minimum required experience."
        ),
        (
            "◷",
            "Availability",
            "Candidates must have enough available "
            "hours to meet the weekly commitment."
        )
    ]

    columns = st.columns(3)

    for i, (icon, title, description) in enumerate(
        filters
    ):

        with columns[i]:

            render_html(f"""
            <div class="content-card">

                <div class="stat-icon">
                    {icon}
                </div>

                <div class="section-title">
                    {title}
                </div>

                <div class="section-description">
                    {description}
                </div>

            </div>
            """)

# ==========================================
# 14. FOOTER
# ==========================================

render_html("""
<div class="footer">

    <b>cofound.</b>
    — Connect. Collaborate. Create.<br>

    AI Project & Collaborator Matching Platform<br>

    Introduction to Artificial Intelligence · 2026/2027

</div>
""")