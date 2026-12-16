import os
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "clave-secreta-sistema-academico-2026")

@app.route("/", methods=["GET", "POST"])
def index():
    if "estudiantes" not in session:
        session["estudiantes"] = []

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        nota_mc = float(request.form.get("nota_mc", 0))
        nota_fc = float(request.form.get("nota_fc", 0))
        asistencia = float(request.form.get("asistencia", 0))
        nota_rec_str = request.form.get("nota_rec", "").strip()

        promedio = (nota_mc + nota_fc) / 2
        nota_rec_display = "-"
        promedio_final = promedio

        if asistencia < 70:
            estado = "Reprueba por faltas"
            aprobado = False
            badge = "danger"
        elif promedio >= 7:
            estado = "Aprueba"
            aprobado = True
            badge = "success"
        elif promedio >= 5:
            if nota_rec_str == "":
                return render_template(
                    "index.html",
                    estudiantes=session["estudiantes"],
                    resumen=calcular_resumen(session["estudiantes"]),
                    pedir_recuperacion=True,
                    datos_previos={
                        "nombre": nombre,
                        "nota_mc": nota_mc,
                        "nota_fc": nota_fc,
                        "asistencia": asistencia,
                        "promedio": round(promedio, 2)
                    }
                )
            nota_rec = float(nota_rec_str)
            nota_rec_display = f"{nota_rec:.2f}"
            promedio_final = (promedio + nota_rec) / 2
            if promedio_final >= 7:
                estado = "Aprueba en recuperación"
                aprobado = True
                badge = "success"
            else:
                estado = "Reprueba en recuperación"
                aprobado = False
                badge = "danger"
        else:
            estado = "Reprueba por notas"
            aprobado = False
            badge = "danger"

        estudiantes = session["estudiantes"]
        estudiantes.append({
            "nombre": nombre,
            "nota_mc": f"{nota_mc:.2f}",
            "nota_fc": f"{nota_fc:.2f}",
            "asistencia": f"{asistencia:.1f}%",
            "promedio": f"{promedio:.2f}",
            "nota_rec": nota_rec_display,
            "promedio_final": f"{promedio_final:.2f}",
            "estado": estado,
            "aprobado": aprobado,
            "badge": badge
        })
        session["estudiantes"] = estudiantes
        session.modified = True
        return redirect(url_for("index"))

    estudiantes = session.get("estudiantes", [])
    return render_template(
        "index.html",
        estudiantes=estudiantes,
        resumen=calcular_resumen(estudiantes),
        pedir_recuperacion=False,
        datos_previos=None
    )

@app.route("/limpiar", methods=["POST"])
def limpiar():
    session["estudiantes"] = []
    session.modified = True
    return redirect(url_for("index"))

def calcular_resumen(estudiantes):
    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["aprobado"])
    reprobados = total - aprobados
    return {"total": total, "aprobados": aprobados, "reprobados": reprobados}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
