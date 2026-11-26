from flask import render_template, url_for
from models import Feirantes, Localizacao
from config import app


@app.route("/mapa")
def mapa():

    lista = Localizacao.query.join(Feirantes).filter(
        Feirantes.status == "ativo"
    ).all()

    pontos = []

    for loc in lista:
        feirante = loc.feirante

        pontos.append({
            "nome": feirante.perfil.nome_barraca if feirante.perfil else feirante.nome,
            "categoria": feirante.perfil.categoria if feirante.perfil else "",
            "endereco": loc.endereco,
            "abertura": loc.hora_abertura,
            "fechamento": loc.hora_fechamento,
            "latitude": loc.latitude,
            "longitude": loc.longitude,
            "link": url_for("comerciante", id=feirante.id)
        })

    return render_template(
        "mapa.html",
        pontos=pontos
    )
