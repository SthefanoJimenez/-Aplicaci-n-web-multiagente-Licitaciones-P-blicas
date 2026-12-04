"""Mi experiencia: contratos que ya ejecutó la empresa (Taller S14, 04/12/2026, pedido del experto).

Rutas bajo /perfil, que auth.PRIVATE_PREFIXES ya protege con sesión iniciada. Cada empresa solo ve y borra
sus propios contratos (services/experience.py busca por la empresa de la sesión).
"""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy.exc import SQLAlchemyError

import auth
from services import accounts, company_documents, experience

bp = Blueprint("experience", __name__)


def init_app(app):
    app.register_blueprint(bp)


def unavailable():
    return render_template("documents/problem.html", title="No se pudo consultar su experiencia",
                           message="Intente de nuevo en unos minutos. No se ha modificado su experiencia."), 503


@bp.route("/perfil/experiencia", methods=["GET", "POST"])
def index():
    values, errors = {}, {}
    try:
        factory = auth.store()
        if request.method == "POST":
            values, errors = experience.validate(request.form)
            if not errors:
                try:
                    experience.add_record(factory, g.current_user["id"], values)
                    flash("Contrato agregado a su experiencia.", "success")
                    return redirect(url_for("experience.index"))
                except experience.ExperienceError as error:
                    errors["description"] = str(error)
        records = experience.list_records(factory, g.current_user["id"])
    except SQLAlchemyError:
        return unavailable()
    return render_template("experience/index.html", records=records, values=values, errors=errors,
                           totals=experience.totals(records), category_labels=accounts.CATEGORY_LABELS,
                           evidence_types=experience.EVIDENCE_TYPES, max_records=experience.MAX_RECORDS,
                           without_documents=sum(1 for r in records if not r["documents"])), \
        (400 if errors else 200)


@bp.post("/perfil/experiencia/<int:record_id>/eliminar")
def delete(record_id):
    try:
        if not experience.delete_record(auth.store(), g.current_user["id"], record_id):
            abort(404)
    except SQLAlchemyError:
        return unavailable()
    flash("Contrato quitado de su experiencia.", "success")
    return redirect(url_for("experience.index"))


@bp.post("/perfil/experiencia/<int:record_id>/documentos")
def add_document(record_id):
    """Sube el sustento de un contrato: contrato, orden, conformidad o comprobante (04/12/2026)."""
    anchor = url_for("experience.index") + f"#contrato-{record_id}"
    try:
        pdf = company_documents.read_pdf(request.files.get("file"))
        result = experience.add_document(auth.store(), g.current_user["id"], record_id,
                                         request.form.get("kind", ""), pdf)
    except (experience.ExperienceError, company_documents.DocumentError) as error:
        flash(str(error), "error")
        return redirect(anchor)
    except SQLAlchemyError:
        return unavailable()
    flash("Ya estaba en Documentos de mi empresa: se movió a este contrato." if result == "moved"
          else "Sustento guardado. Solo su empresa puede verlo.", "success")
    return redirect(anchor)


@bp.post("/perfil/experiencia/documentos/<int:document_id>/eliminar")
def delete_document(document_id):
    try:
        if not experience.delete_document(auth.store(), g.current_user["id"], document_id):
            abort(404)
    except SQLAlchemyError:
        return unavailable()
    flash("Sustento eliminado.", "success")
    return redirect(url_for("experience.index"))