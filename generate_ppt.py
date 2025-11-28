from pptx import Presentation
from pptx.util import Pt


def add_title_slide(prs: Presentation, title: str, subtitle: str = ""):
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    if subtitle:
        slide.placeholders[1].text = subtitle


def add_bullets_slide(prs: Presentation, title: str, bullets: list[str]):
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    slide.shapes.title.text = title
    tf = slide.placeholders[1].text_frame
    tf.clear()
    for i, bullet in enumerate(bullets):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = bullet
        p.font.size = Pt(20)
        p.level = 0


def build_presentation() -> Presentation:
    prs = Presentation()

    # Cover
    add_title_slide(prs, "Notes Sharing Platform", "Flask • SQLAlchemy • Bootstrap")

    # Overview
    add_bullets_slide(
        prs,
        "Overview",
        [
            "A simple platform to upload, browse, and download study notes",
            "Tech: Flask, SQLAlchemy, Flask-Login, Flask-WTF, Bootstrap",
            "Features: Auth, uploads, search, comments, and secure downloads",
        ],
    )

    # Architecture
    add_bullets_slide(
        prs,
        "Architecture",
        [
            "Routes & app config: app.py",
            "ORM models: models.py (User, Note, Comment)",
            "Forms & validators: forms.py",
            "Templates: Jinja2 under templates/",
            "Static assets: static/style.css",
            "SQLite DB: instance/notes.db; uploads saved in uploads/",
        ],
    )

    # Data Model
    add_bullets_slide(
        prs,
        "Data Model",
        [
            "User: id, name, email, password_hash, relationships",
            "Note: id, title, subject, semester, file_path, uploaded_by, timestamp",
            "Comment: id, note_id, user_id, comment_text, timestamp",
        ],
    )

    # Key Features
    add_bullets_slide(
        prs,
        "Key Features",
        [
            "Signup/Login with hashed passwords (generate_password_hash)",
            "Upload documents (PDF/DOC/DOCX) with validation",
            "Search by subject/semester",
            "Note detail with comments",
            "Download requires authentication",
            "Flash messages and inline form errors",
            "Password show/hide toggle, improved UX",
        ],
    )

    # Security Practices
    add_bullets_slide(
        prs,
        "Security Practices",
        [
            "Absolute paths for DB/uploads to avoid OS path issues",
            "secure_filename for uploads",
            "Allowed extensions and MAX_CONTENT_LENGTH (16 MB)",
            "login_required for download route",
            "SQLAlchemy 2.0-safe session.get usage",
        ],
    )

    # Demo Flow
    add_bullets_slide(
        prs,
        "Demo Flow",
        [
            "Signup → Login",
            "Upload a document",
            "Browse notes on Home/Search",
            "Open Note detail → Add comments",
            "Download file (requires login)",
        ],
    )

    # Setup & Run
    add_bullets_slide(
        prs,
        "Setup & Run",
        [
            "Install deps: pip install -r requirements.txt",
            "Run dev server: python app.py",
            "Access: http://127.0.0.1:5000/",
            "For production: use WSGI (e.g., waitress), set SECRET_KEY env, debug off",
        ],
    )

    # Future Work
    add_bullets_slide(
        prs,
        "Future Enhancements",
        [
            "Private/Public note visibility and ownership controls",
            "Pagination for lists/search",
            "Email confirmation and password reset",
            "MIME sniffing and antivirus scan on uploads",
            "Role-based permissions and admin dashboard",
        ],
    )

    return prs


def main():
    prs = build_presentation()
    prs.save("NotesApp_Seminar.pptx")
    print("Generated: NotesApp_Seminar.pptx")


if __name__ == "__main__":
    main()

