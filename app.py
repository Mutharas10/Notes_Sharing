import os
from flask import Flask, render_template, redirect, url_for, request, flash, send_from_directory, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import db, User, Note, Comment
from forms import LoginForm, SignupForm, UploadForm, CommentForm

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secretkey'

# Ensure absolute paths for database and uploads to avoid OS/path issues
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
UPLOADS_DIR = os.path.join(BASE_DIR, 'uploads')
os.makedirs(INSTANCE_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(INSTANCE_DIR, 'notes.db')
app.config['UPLOAD_FOLDER'] = UPLOADS_DIR
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    # SQLAlchemy 2.0: use session.get instead of Query.get
    return db.session.get(User, int(user_id))

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    notes = Note.query.order_by(Note.timestamp.desc()).all()
    return render_template('index.html', notes=notes)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = SignupForm()
    if form.validate_on_submit():
        hashed_pw = generate_password_hash(form.password.data)
        user = User(name=form.name.data, email=form.email.data, password_hash=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash('Signup successful! Please login.')
        return redirect(url_for('login'))
    return render_template('signup.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid credentials')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    form = UploadForm()
    if form.validate_on_submit():
        file = form.file.data
        filename = secure_filename(file.filename)
        if not allowed_file(filename):
            flash('Invalid file type. Allowed: PDF, DOC, DOCX', 'danger')
            return render_template('upload.html', form=form)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        note = Note(title=form.title.data, subject=form.subject.data,
                    semester=form.semester.data, file_path=filename,
                    uploaded_by=current_user.id)
        db.session.add(note)
        db.session.commit()
        flash('Note uploaded successfully!')
        return redirect(url_for('index'))
    return render_template('upload.html', form=form)

@app.route('/download/<filename>')
@login_required
def download(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

@app.errorhandler(413)
def too_large(e):
    flash('File too large. Max size is 16 MB.', 'warning')
    return redirect(url_for('upload'))

@app.route('/note/<int:note_id>', methods=['GET', 'POST'])
def note_detail(note_id):
    # SQLAlchemy 2.0 compatible get with manual 404 handling
    note = db.session.get(Note, note_id)
    if note is None:
        abort(404)
    form = CommentForm()
    if form.validate_on_submit() and current_user.is_authenticated:
        comment = Comment(note_id=note.id, user_id=current_user.id,
                          comment_text=form.comment_text.data)
        db.session.add(comment)
        db.session.commit()
        return redirect(url_for('note_detail', note_id=note.id))
    comments = Comment.query.filter_by(note_id=note.id).order_by(Comment.timestamp.desc()).all()
    return render_template('note_detail.html', note=note, form=form, comments=comments)

@app.route('/search')
def search():
    query = request.args.get('q')
    results = Note.query.filter((Note.subject.contains(query)) | (Note.semester.contains(query))).all()
    return render_template('notes.html', notes=results, query=query)

if __name__ == '__main__':
    app.run(debug=True)
