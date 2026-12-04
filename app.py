import secrets
import string
from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Generador de Contraseñas</title>
    <style>
        body {
            font-family: system-ui, -apple-system, sans-serif;
            background-color: #0f172a;
            color: #f8fafc;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            padding: 20px;
        }
        .card {
            background: #1e293b;
            padding: 32px;
            border-radius: 14px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.3);
            width: 100%;
            max-width: 420px;
        }
        h1 { margin-top: 0; font-size: 1.4rem; text-align: center; }
        .result-box {
            background: #0f172a;
            padding: 16px;
            border-radius: 8px;
            font-family: monospace;
            font-size: 1.25rem;
            text-align: center;
            word-break: break-all;
            margin-bottom: 20px;
            border: 1px solid #334155;
            color: #38bdf8;
        }
        .form-group { margin-bottom: 16px; }
        label { display: flex; justify-content: space-between; align-items: center; cursor: pointer; }
        input[type="number"] {
            width: 70px;
            padding: 6px;
            border-radius: 6px;
            border: 1px solid #475569;
            background: #0f172a;
            color: white;
            font-size: 1rem;
        }
        button {
            width: 100%;
            padding: 12px;
            background-color: #3b82f6;
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            margin-top: 10px;
        }
        button:hover { background-color: #2563eb; }
        .strength {
            text-align: center;
            font-size: 0.9rem;
            margin-top: -10px;
            margin-bottom: 20px;
            color: #94a3b8;
        }
    </style>
</head>
<body>
    <div class="card">
        <h1>Generador de Contraseñas</h1>

        {% if password %}
        <div class="result-box">{{ password }}</div>
        <div class="strength">Seguridad estimada: <strong>{{ fuerza }}</strong></div>
        {% endif %}

        <form method="POST">
            <div class="form-group">
                <label>
                    Longitud (6 - 64):
                    <input type="number" name="longitud" min="6" max="64" value="{{ longitud }}">
                </label>
            </div>
            <div class="form-group">
                <label>
                    Incluir mayúsculas (A-Z)
                    <input type="checkbox" name="mayusculas" {{ 'checked' if mayusculas else '' }}>
                </label>
            </div>
            <div class="form-group">
                <label>
                    Incluir números (0-9)
                    <input type="checkbox" name="numeros" {{ 'checked' if numeros else '' }}>
                </label>
            </div>
            <div class="form-group">
                <label>
                    Incluir símbolos (!@#$%)
                    <input type="checkbox" name="simbolos" {{ 'checked' if simbolos else '' }}>
                </label>
            </div>
            <button type="submit">Generar Contraseña</button>
        </form>
    </div>
</body>
</html>
"""

def evaluar_fuerza(longitud, tipos_usados):
    if longitud >= 14 and tipos_usados >= 3:
        return "Muy fuerte"
    if longitud >= 10 and tipos_usados >= 2:
        return "Fuerte"
    if longitud >= 8:
        return "Media"
    return "Débil"

@app.route("/", methods=["GET", "POST"])
def inicio():
    longitud = 16
    mayusculas = True
    numeros = True
    simbolos = True
    password = ""
    fuerza = ""

    if request.method == "POST":
        try:
            longitud = max(6, min(64, int(request.form.get("longitud", 16))))
        except ValueError:
            longitud = 16

        mayusculas = "mayusculas" in request.form
        numeros = "numeros" in request.form
        simbolos = "simbolos" in request.form

        caracteres = string.ascii_lowercase
        tipos = 1
        if mayusculas:
            caracteres += string.ascii_uppercase
            tipos += 1
        if numeros:
            caracteres += string.digits
            tipos += 1
        if simbolos:
            caracteres += "!@#$%^&*()-_=+"
            tipos += 1

        password = "".join(secrets.choice(caracteres) for _ in range(longitud))
        fuerza = evaluar_fuerza(longitud, tipos)

    return render_template_string(
        HTML_TEMPLATE,
        password=password,
        fuerza=fuerza,
        longitud=longitud,
        mayusculas=mayusculas,
        numeros=numeros,
        simbolos=simbolos,
    )

if __name__ == "__main__":
    app.run(debug=True)