from flask import Flask, render_template, request, redirect, url_for, flash, Response
from config import Config
from models import db, Task, User
from forms import TaskForm,RegisterForm, LoginForm
from flask_migrate import Migrate
from datetime import datetime
from utils import build_task_query, export_tasks  # <-- Importez ici
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, Task


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

migrate = Migrate(app, db)

login_manager = LoginManager(app)
login_manager.login_view = "login"  # redirige vers /login si non connecté

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash("Email déjà utilisé", "danger")
            return redirect(url_for("register"))
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Inscription réussie ✅ Connectez-vous", "success")
        return redirect(url_for("login"))
    return render_template("register.html", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Connexion réussie ✅", "success")
            return redirect(url_for("index"))
        flash("Email ou mot de passe incorrect", "danger")
    return render_template("login.html", form=form)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Déconnecté 👋", "info")
    return redirect(url_for("login"))



@app.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    filter_status = request.args.get("status", "all")
    sort_by = request.args.get("sort", "date")
    
    query = build_task_query(filter_status, sort_by).filter_by(user_id=current_user.id) if current_user.is_authenticated else build_task_query(filter_status, sort_by).filter_by(user_id=None)
    tasks = query.paginate(page=page, per_page=5)
    
    return render_template("index.html", tasks=tasks,
                           filter_status=filter_status, sort_by=sort_by, now=datetime.utcnow())

@app.route("/export", methods=["POST"])
def export():
    format = request.form.get("format")
    filter_status = request.args.get("status", "all")
    sort_by = request.args.get("sort", "date")
    query = build_task_query(filter_status, sort_by)
    tasks = query.all()
    return export_tasks(format, tasks)

# ...le reste du code inchangé...

def tasks_to_table(tasks):
    """Convertit une liste de tâches en une liste de dictionnaires."""
    table = []
    for task in tasks:
        table.append({
            "title": task.title,
            "done": task.done,
            "created_at": task.created_at,
            "deadline": task.deadline
        })
    return table

def build_task_query(filter_status, sort_by):
    query = Task.query

    # --- Filtrage ---
    if filter_status == "done":
        query = query.filter_by(done=True)
    elif filter_status == "pending":
        query = query.filter_by(done=False)

    # --- Tri ---
    if sort_by == "title":
        query = query.order_by(Task.title.asc())
    elif sort_by == "status":
        query = query.order_by(Task.done.asc())
    else:  # par date
        query = query.order_by(Task.created_at.desc())

    return query

@app.route("/add", methods=["GET", "POST"])
@login_required
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        new_task = Task(
            title=form.title.data,
            done=form.done.data,
            deadline=form.deadline.data,
            user_id=current_user.id
        )
        db.session.add(new_task)
        db.session.commit()
        flash("Tâche ajoutée avec succès ✅", "success")
        return redirect(url_for("index"))
    return render_template("add_task.html", form=form)

@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    form = TaskForm(obj=task)  # pré-remplit le formulaire
    if form.validate_on_submit():
        task.title = form.title.data
        task.done = form.done.data
        task.deadline = form.deadline.data
        db.session.commit()
        flash("Tâche mise à jour ✏️", "info")
        return redirect(url_for("index"))
    return render_template("edit_task.html", form=form)

@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash("Tâche supprimée 🗑️", "warning")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)