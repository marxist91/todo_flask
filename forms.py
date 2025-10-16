from flask_wtf import FlaskForm
from wtforms import StringField, BooleanField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Length, Email, EqualTo
from wtforms.fields import DateTimeLocalField



class RegisterForm(FlaskForm):
    username = StringField("Nom d'utilisateur", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Mot de passe", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirmer", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("S'inscrire")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Mot de passe", validators=[DataRequired()])
    submit = SubmitField("Se connecter")

class TaskForm(FlaskForm):
    title = StringField("Titre", validators=[DataRequired(), Length(min=2, max=120)])
    done = BooleanField("Terminée ?")
    deadline = DateTimeLocalField("Deadline", format="%Y-%m-%dT%H:%M", validators=[], default=None)

    submit = SubmitField("Enregistrer")