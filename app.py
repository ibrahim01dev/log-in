
from flask import Flask, render_template, request, redirect, url_for, flash ,session 
import psycopg
from werkzeug.security import generate_password_hash
import os 
from dotenv import load_dotenv
app = Flask(__name__)

# Charger les variables du fichier .env
load_dotenv()

app = Flask(__name__)

# Clé secrète Flask
app.secret_key = os.getenv("SECRET_KEY")


# Connexion PostgreSQL
def get_db_connection():
    return psycopg.connect(
        dbname="login_db",
        user="postgres",
        password=os.getenv("DB_PASSWORD"),
        host="localhost",
        port="5432"
    )
# Page de connexion
@app.route("/")
def home():
    return render_template("index.html")


# Page d'inscription
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Veuillez remplir tous les champs.")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Les mots de passe ne correspondent pas.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Le mot de passe doit contenir au moins 8 caractères.")
            return redirect(url_for("register"))

        # Hachage du mot de passe
        password_hash = generate_password_hash(password)

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO users (name, email, password_hash)
                        VALUES (%s, %s, %s)
                        """,
                        (name, email, password_hash)
                    )

            flash("Inscription réussie ! Vous pouvez vous connecter.")
            return redirect(url_for("home"))

        except psycopg.errors.UniqueViolation:
            flash("Cette adresse email existe déjà.")
            return redirect(url_for("register"))

    return render_template("register.html")


from werkzeug.security import check_password_hash

@app.route("/login", methods=["POST"])
def login():

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT name, password_hash FROM users WHERE email = %s",
                (email,)
            )
            user = cur.fetchone()

    if user and check_password_hash(user[1], password):
        session["name"] = user[0]
        return redirect(url_for("welcome"))

    flash("Email ou mot de passe incorrect.", "error")
    return redirect(url_for("home"))

@app.route("/welcome")
def welcome():

    if "name" not in session:
        return redirect(url_for("home"))

    return render_template("welcome.html", name=session["name"])
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)
