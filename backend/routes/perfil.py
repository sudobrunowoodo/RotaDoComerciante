from flask import render_template, request, redirect, url_for
from db import db
from flask_login import login_required, current_user
from models import Perfil_feirantes
from validators import validar_perfil, CATEGORIAS
from config import app


@app.route("/perfil", methods=["GET", "POST"])
@login_required
def perfil():

    perfil_atual = Perfil_feirantes.query.filter_by(
        feirante_id=current_user.id
    ).first()

    if request.method == "GET":
        dados = {}

        if perfil_atual is not None:
            dados = {
                "barracaForm": perfil_atual.nome_barraca,
                "categoriaForm": perfil_atual.categoria,
                "descricaoForm": perfil_atual.descricao
            }

        return render_template(
            "perfil.html",
            dados=dados,
            categorias=CATEGORIAS,
            erro=None,
            salvo=request.args.get("salvo") == "1"
        )

    nome_barraca = request.form.get("barracaForm", "").strip()
    categoria = request.form.get("categoriaForm", "").strip()
    descricao = request.form.get("descricaoForm", "").strip()

    erro = validar_perfil(
        nome_barraca,
        categoria,
        descricao
    )

    if erro:
        return render_template(
            "perfil.html",
            dados=request.form,
            categorias=CATEGORIAS,
            erro=erro,
            salvo=False
        ), 400

    if perfil_atual is None:
        perfil_atual = Perfil_feirantes(feirante_id=current_user.id)
        db.session.add(perfil_atual)

    perfil_atual.nome_barraca = nome_barraca
    perfil_atual.categoria = categoria
    perfil_atual.descricao = descricao

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()

        return render_template(
            "perfil.html",
            dados=request.form,
            categorias=CATEGORIAS,
            erro="Não foi possível salvar o perfil.",
            salvo=False
        ), 500

    return redirect(url_for("perfil", salvo="1"))
