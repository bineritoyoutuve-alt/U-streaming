from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename
import json
import os
import bcrypt

app = Flask(__name__)
app.secret_key = "clave_super_segura_u_streaming"

ARCHIVO = "plataformas.json"

# =========================
# 🔐 LOGIN SAAS REAL
# =========================
USUARIO_ADMIN = "admin"

# ⚠️ GENERA UNA VEZ Y PEGA AQUÍ (ejemplo abajo)
PASSWORD_HASH = b'$2b$12$6ndZU4Jco56TFvpvN.HAU.dj6Wu1kHKbO0nRFAVJ.aBiHiyIx79ca'

# =========================
# 📦 JSON DB
# =========================
def cargar():
    if not os.path.exists(ARCHIVO):
        return []
    with open(ARCHIVO, "r", encoding="utf-8") as f:
        return json.load(f)

def guardar(data):
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# =========================
# 🏠 HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html", plataformas=cargar())

# =========================
# 🔐 LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        user = request.form["user"]
        password = request.form["password"].encode()

        if user == USUARIO_ADMIN and bcrypt.checkpw(password, b'$2b$12$6ndZU4Jco56TFvpvN.HAU.dj6Wu1kHKbO0nRFAVJ.aBiHiyIx79ca'):
            session["admin"] = True
            return redirect(url_for("admin"))
        else:
            error = "Credenciales incorrectas"

    return render_template("login.html", error=error)

# =========================
# 🧠 ADMIN PANEL
# =========================
@app.route("/admin")
def admin():

    if not session.get("admin"):
        return redirect(url_for("login"))

    plataformas = cargar()

    total = len(plataformas)

    visibles = sum(
        1 for p in plataformas
        if p.get("activo", True)
    )

    ocultas = total - visibles

    return render_template(
        "admin.html",
        plataformas=plataformas,
        total=total,
        visibles=visibles,
        ocultas=ocultas
    )

# =========================
# ➕ AGREGAR
# =========================
@app.route("/agregar", methods=["POST"])
def agregar():
    if not session.get("admin"):
        return redirect(url_for("login"))

    data = cargar()

    imagen = request.files["imagen"]

    nuevo = {
    "id": request.form["id"],
    "nombre": request.form["nombre"],
    "descripcion": request.form["descripcion"],
    "detalles": request.form["detalles"],
    "precio": request.form["precio"],
    "categoria": request.form["categoria"],
    "activo": True
}

    if imagen:
        extension = imagen.filename.split(".")[-1]
        nombre_archivo = f"{nuevo['id']}.{extension}"

        ruta = os.path.join("static", "img", nombre_archivo)

        imagen.save(ruta)

    data.append(nuevo)
    guardar(data)

    return redirect(url_for("admin"))

# =========================
# 🗑 ELIMINAR
# =========================
@app.route("/eliminar/<id>")
def eliminar(id):
    if not session.get("admin"):
        return redirect(url_for("login"))

    data = cargar()
    data = [p for p in data if p["id"] != id]

    guardar(data)
    return redirect(url_for("admin"))

# =========================
# ✏ EDITAR
# =========================
@app.route("/editar/<id>", methods=["POST"])
def editar(id):
    if not session.get("admin"):
        return redirect(url_for("login"))

    data = cargar()

    for p in data:
        if p["id"] == id:
            p["nombre"] = request.form["nombre"]
            p["descripcion"] = request.form["descripcion"]
            p["detalles"] = request.form["detalles"]
            p["precio"] = request.form["precio"]

    guardar(data)
    return redirect(url_for("admin"))


# =========================
# 👁 MOSTRAR / OCULTAR
# =========================
@app.route("/toggle/<id>")
def toggle(id):
    if not session.get("admin"):
        return redirect(url_for("login"))

    data = cargar()

    for p in data:
        if p["id"] == id:
            p["activo"] = not p.get("activo", True)

    guardar(data)

    return redirect(url_for("admin"))

# =========================
# 🚪 LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("home"))

# =========================
# ▶ RUN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)