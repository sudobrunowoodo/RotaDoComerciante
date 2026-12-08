from datetime import datetime
from math import isfinite
import re
import requests


def limpar_cnpj(cnpj):
    return re.sub(r"\D", "", cnpj or "")


def verificar_cnpj(cnpj):

    cnpj = ''.join(filter(str.isdigit, cnpj))

    try:
        resposta = requests.get(
            f'https://publica.cnpj.ws/cnpj/{cnpj}',
            timeout=10
        )

        if resposta.status_code == 200:
            dados = resposta.json()

            return dados.get('estabelecimento', {}).get('situacao_cadastral') == 'Ativa'

        return False

    except requests.RequestException:
        return False


def validar_feirante(nome, email, senha, cnpj):

    if nome == "":
        return "Informe o nome."

    if len(nome) > 80:
        return "O nome deve ter no máximo 80 caracteres."

    if email == "":
        return "Informe o e-mail."

    if len(email) > 120:
        return "O e-mail deve ter no máximo 120 caracteres."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "E-mail inválido."

    if senha is not None and len(senha) < 6:
        return "A senha deve ter pelo menos 6 caracteres."

    if cnpj is not None and len(cnpj) != 14:
        return "O CNPJ deve ter 14 números."

    return None


CATEGORIAS = [
    "Frutas e verduras",
    "Comidas e bebidas",
    "Artesanato",
    "Roupas e acessórios",
    "Temperos e grãos",
    "Outros"
]


def validar_perfil(nome_barraca, categoria, descricao):

    if nome_barraca == "":
        return "Informe o nome da barraca."

    if len(nome_barraca) > 80:
        return "O nome da barraca deve ter no máximo 80 caracteres."

    if categoria not in CATEGORIAS:
        return "Escolha uma categoria."

    if descricao == "":
        return "Conte um pouco sobre a sua barraca."

    if len(descricao) > 200:
        return "A descrição deve ter no máximo 200 caracteres."

    return None


def validar_produto(nome, descricao, preco_texto, foto):

    if nome == "":
        return "Informe o nome do produto."

    if len(nome) > 80:
        return "O nome deve ter no máximo 80 caracteres."

    if len(descricao) > 200:
        return "A descrição deve ter no máximo 200 caracteres."

    if len(foto) > 255:
        return "A foto deve ter no máximo 255 caracteres."

    if foto != "" and not foto.startswith(("http://", "https://")):
        return "O link da foto deve começar com http:// ou https://."

    try:
        preco = float(preco_texto.replace(",", "."))
    except ValueError:
        return "Preço inválido."

    if not isfinite(preco) or preco <= 0:
        return "O preço deve ser maior que zero."

    return None


def hora_valida(texto):

    try:
        datetime.strptime(texto, "%H:%M")
        return True
    except (ValueError, TypeError):
        return False


def validar_localizacao(
    latitude_texto,
    longitude_texto,
    endereco,
    hora_abertura,
    hora_fechamento
):

    try:
        latitude = float(latitude_texto.replace(",", "."))
        longitude = float(longitude_texto.replace(",", "."))
    except ValueError:
        return "Latitude e longitude devem ser números."

    if not isfinite(latitude) or not -90 <= latitude <= 90:
        return "Latitude inválida."

    if not isfinite(longitude) or not -180 <= longitude <= 180:
        return "Longitude inválida."

    if endereco == "":
        return "Informe o endereço."

    if len(endereco) > 200:
        return "O endereço deve ter no máximo 200 caracteres."

    if not hora_valida(hora_abertura):
        return "Horário de abertura inválido. Use HH:MM."

    if not hora_valida(hora_fechamento):
        return "Horário de fechamento inválido. Use HH:MM."

    abertura = datetime.strptime(hora_abertura, "%H:%M").time()
    fechamento = datetime.strptime(hora_fechamento, "%H:%M").time()

    if abertura == fechamento:
        return "A abertura e o fechamento não podem ser no mesmo horário."

    return None
