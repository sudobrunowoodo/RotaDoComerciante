from flask import render_template, request, abort
from models import Feirantes, Perfil_feirantes
from validators import CATEGORIAS
from config import app


@app.route("/comerciantes")
def comerciantes():

    categoria = request.args.get("categoria", "").strip()

    consulta = Feirantes.query.outerjoin(
        Perfil_feirantes,
        Perfil_feirantes.feirante_id == Feirantes.id
    ).filter(
        Feirantes.status == "ativo"
    )

    if categoria in CATEGORIAS:
        consulta = consulta.filter(Perfil_feirantes.categoria == categoria)

    lista = consulta.order_by(Feirantes.nome).all()

    return render_template(
        "comerciantes.html",
        comerciantes=lista,
        categorias=CATEGORIAS,
        categoria=categoria
    )


@app.route("/comerciantes/<int:id>")
def comerciante(id):

    feirante = Feirantes.query.filter_by(
        id=id,
        status="ativo"
    ).first()

    if feirante is None:
        abort(404)

    return render_template(
        "comerciante.html",
        feirante=feirante
    )
