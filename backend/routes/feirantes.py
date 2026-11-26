from flask import render_template, request, redirect, url_for, abort
from db import db
from flask_login import login_user, login_required, logout_user, current_user
from models import Feirantes
import bcrypt as bp
from validators import verificar_cnpj, validar_feirante, limpar_cnpj
from config import app, lm


@app.route('/')
def front_page():
    feirantes = db.session.query(Feirantes).all()
    return render_template('front_page.html', feirantes=feirantes)

@app.route('/home')
@login_required
def home():
    feirantes = db.session.query(Feirantes).all()
    return render_template('home.html', feirantes=feirantes)


@lm.user_loader
def user_loader(id):
    feirante = db.session.query(Feirantes).filter_by(id=int(id)).first()
    return feirante

@app.route('/registrar', methods = ['GET', 'POST'])
def registrar():
    if request.method == 'GET':
        return render_template('registrar.html', dados={}, erro=None)
    elif request.method == 'POST':
        nome = request.form.get('nomeForm', '').strip()
        email = request.form.get('emailForm', '').strip().lower()
        senha = request.form.get('senhaForm', '')
        cnpj = limpar_cnpj(request.form.get('cnpjForm', ''))

        erro = validar_feirante(nome, email, senha, cnpj)

        if erro is None and db.session.query(Feirantes).filter_by(email=email).first():
            erro = 'Este e-mail já está cadastrado.'

        if erro is None and db.session.query(Feirantes).filter_by(cnpj=cnpj).first():
            erro = 'Este CNPJ já está cadastrado.'

        if erro:
            return render_template('registrar.html', dados=request.form, erro=erro), 400

        status_bol = verificar_cnpj(cnpj)

        if status_bol is None:
            return render_template(
                'registrar.html',
                dados=request.form,
                erro='Não foi possível consultar o CNPJ agora. Tente novamente em alguns minutos.'
            ), 503

        if not status_bol:
            return render_template(
                'registrar.html',
                dados=request.form,
                erro='Este CNPJ não está ativo na Receita Federal. Só CNPJs ativos podem se cadastrar.'
            ), 402

        status = "ativo"

        senha_hash = bp.hashpw(senha.encode('utf-8'), bp.gensalt())

        novo_feirante = Feirantes (nome=nome, email=email, senha=senha_hash, cnpj=cnpj, status=status)
        db.session.add(novo_feirante)

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return render_template(
                'registrar.html',
                dados=request.form,
                erro='Não foi possível concluir o cadastro.'
            ), 500

        login_user(novo_feirante)
        return redirect(url_for('perfil'))

@app.route('/deletar/<int:id>', methods=['POST'])
@login_required
def deletar(id):
    if id != current_user.id:
        abort(404)

    feirante = db.session.query(Feirantes).filter_by(id=id).first()
    if feirante is None:
        abort(404)

    logout_user()
    db.session.delete(feirante)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        abort(500)

    return redirect(url_for('front_page'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html', erro=None)
    elif request.method == 'POST':
        email = request.form.get('emailForm', '').strip().lower()
        senha = request.form.get('senhaForm', '')

        user = db.session.query(Feirantes).filter_by(email= email).first()

        if user and bp.checkpw(senha.encode('utf-8'), user.senha):
            login_user(user)

            proxima = request.args.get('next', '')
            if proxima.startswith('/') and not proxima.startswith('//') and '\\' not in proxima:
                return redirect(proxima)

            return redirect(url_for('perfil'))

        return render_template('login.html', erro='Email ou senha incorretos.'), 401


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('front_page'))


@app.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if id != current_user.id:
        abort(404)

    feirante = db.session.query(Feirantes).filter_by(id=id).first()
    if feirante is None:
        abort(404)

    if request.method == 'GET':
        return render_template('editar_feirante.html', feirante=feirante, erro=None)
    elif request.method == 'POST':
        nome = request.form.get('nomeForm', '').strip()
        email = request.form.get('emailForm', '').strip().lower()

        erro = validar_feirante(nome, email, None, None)

        if erro is None:
            outro = db.session.query(Feirantes).filter_by(email=email).first()
            if outro and outro.id != feirante.id:
                erro = 'Este e-mail já está cadastrado.'

        if erro:
            return render_template('editar_feirante.html', feirante=feirante, erro=erro), 400

        feirante.nome = nome
        feirante.email = email

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            return render_template(
                'editar_feirante.html',
                feirante=feirante,
                erro='Não foi possível alterar os dados.'
            ), 500

        return redirect(url_for('home'))
