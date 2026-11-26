# Rota do Comerciante — Backend

API/servidor web em Flask para cadastro de feirantes, produtos e localizações.

## Requisitos

- **Python 3.10 ou superior** (testado com 3.11, 3.13 e 3.14)
- **pip** (já vem com o Python)
- **Conexão com a internet** (o cadastro consulta a BrasilAPI para validar o CNPJ)

O banco de dados é SQLite, que já vem com o Python. Não é preciso instalar nada além disso.

## Dependências

| Pacote | Para que serve |
|---|---|
| `Flask` | Framework web (já inclui o Jinja2, usado nos templates) |
| `Flask-SQLAlchemy` | ORM e conexão com o banco SQLite |
| `Flask-Login` | Controle de login e sessão |
| `bcrypt` | Hash de senhas |
| `Flask-WTF` | Proteção CSRF nos formulários |
| `requests` | Consulta de CNPJ na BrasilAPI |

## Instalação

Na pasta `backend`, crie um ambiente virtual e instale as dependências.

**Windows (PowerShell ou CMD):**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

```bash
pip install -r requirements.txt
```

## Estrutura de pastas esperada

Todas as páginas ficam na pasta `frontend`, que o Flask usa como pasta de templates.
Por isso, a pasta `frontend` precisa ficar **ao lado** do `backend`:

```
RotaDoComerciante/
├── backend/
│   ├── main.py              # ponto de entrada
│   ├── config.py            # app, Flask-Login, CSRF, banco e pasta de templates
│   ├── validators.py        # validações + verificar_cnpj (BrasilAPI)
│   ├── db.py                # instância do SQLAlchemy
│   ├── models.py            # tabelas (Feirantes, Perfil_feirantes, Produtos, Localizacao)
│   ├── routes/
│   │   ├── feirantes.py     # cadastro, login, logout, editar e apagar conta
│   │   ├── perfil.py        # painel do feirante
│   │   ├── produtos.py      # catálogo público + CRUD de produtos
│   │   ├── localizacoes.py  # CRUD da localização
│   │   ├── comerciantes.py  # lista e página pública de cada banca
│   │   └── mapa.py          # mapa público
│   └── requirements.txt
└── frontend/
    ├── base.html            # cabeçalho, rodapé e CSS comuns
    ├── front_page.html, registrar.html, login.html
    ├── catalogo.html, comerciantes.html, comerciante.html, mapa.html
    ├── perfil.html, home.html, editar_feirante.html
    ├── meus_produtos.html, form_produto.html
    └── localizacoes.html, form_localizacao.html
```

## Configuração (variáveis de ambiente)

| Variável | Para que serve |
|---|---|
| `SECRET_KEY` | Chave que assina o cookie de login. **Obrigatória em produção.** Sem ela, uma chave aleatória é gerada a cada início e todos os logins caem ao reiniciar. |
| `FLASK_DEBUG` | Coloque `1` só no seu computador para ligar o modo debug. Nunca em produção. |

Gerar uma chave: `python -c "import secrets; print(secrets.token_hex(32))"`

**Windows (PowerShell):** `$env:SECRET_KEY="cole-a-chave"` e `$env:FLASK_DEBUG="1"`
**Linux / macOS:** `export SECRET_KEY="cole-a-chave"` e `export FLASK_DEBUG=1`

## Como rodar

Com o ambiente virtual ativado, dentro da pasta `backend`:

```bash
python main.py
```

O servidor sobe em `http://127.0.0.1:5000`. As tabelas são criadas
automaticamente na primeira execução (`db.create_all()`), e o arquivo
`dados.db` é gerado pelo Flask-SQLAlchemy (normalmente dentro da pasta `instance/`).

## Rotas principais

| Rota | Descrição |
|---|---|
| `/` | Página inicial pública |
| `/produtos` | Catálogo público, com busca e filtro por categoria |
| `/comerciantes`, `/comerciantes/<id>` | Lista pública de bancas e a página de cada uma |
| `/mapa` | Mapa público com a localização das bancas |
| `/registrar` | Cadastro de feirante. Consulta o CNPJ na BrasilAPI: **CNPJ inativo responde 402 e não é salvo**; se a API estiver fora do ar, responde 503 |
| `/login`, `/logout` | Autenticação |
| `/perfil` | Painel do feirante: dados da barraca e atalhos (exige login) |
| `/meus-produtos` | Lista, cadastra, edita e remove os produtos do feirante (exige login) |
| `/localizacoes` | Cadastra, edita e remove a localização da barraca (exige login) |
| `/home` | Lista de feirantes (exige login) |
| `/editar/<id>`, `/deletar/<id>` | Edita ou apaga a **própria** conta (exige login) |

### Onde fica cada coisa

- Páginas públicas (visual da página inicial): `frontend/`. As páginas internas novas herdam de `frontend/base.html`, que tem o cabeçalho, o rodapé e o CSS.
- Rotas: uma por área em `backend/routes/` (`feirantes.py`, `produtos.py`, `localizacoes.py`, `comerciantes.py`, `mapa.py`, `perfil.py`), registradas em `routes/__init__.py`.
- O mapa usa Leaflet e OpenStreetMap, carregados da internet.

## Problemas comuns

- **Erro `no such column` (ex.: `feirantes.cnpj`)**: o banco foi criado por uma versão antiga. Apague `backend/instance/dados.db` e rode de novo para recriar as tabelas.
- **`400 Bad Request: The CSRF token is missing`**: todo `<form method="post">` precisa do campo `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">`.

- **`TemplateNotFound: registrar.html`**: o arquivo não está em `../frontend`. Confira se a pasta `frontend` está ao lado do `backend`.
- **Erro ao instalar o `bcrypt`**: atualize o pip com `python -m pip install --upgrade pip` e tente de novo.
- **"Não foi possível consultar o CNPJ" (503)**: sem internet ou a BrasilAPI fora do ar. Tente de novo mais tarde.
