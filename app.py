"""
app.py - Aplicação principal do PlantCare

Sistema web para gerenciamento de cuidados com plantas domésticas.
Desenvolvido com Flask + SQLAlchemy + SQLite, seguindo o padrão
de templates Jinja2. Não utiliza front-end framework (JS puro)
nem serviços externos.

Para executar:
    python app.py

O servidor sobe em http://127.0.0.1:5000
"""

import os
from datetime import datetime, date
from uuid import uuid4

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, abort
)
from werkzeug.utils import secure_filename

from models import db, Planta, RegistroRega, RegistroAdubacao

# ---------------------------------------------------------------------------
# Configuração da aplicação
# ---------------------------------------------------------------------------

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "img", "uploads")
EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "webp", "gif"}

app = Flask(__name__)
app.config["SECRET_KEY"] = "plantcare-projeto-integrador-chave-secreta"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    BASE_DIR, "instance", "plantcare.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB por upload

db.init_app(app)


# ---------------------------------------------------------------------------
# Filtros e funções auxiliares para os templates (Jinja2)
# ---------------------------------------------------------------------------

@app.template_filter("data_br")
def formatar_data_br(valor):
    """Formata um objeto date/datetime no padrão brasileiro DD/MM/AAAA."""
    if valor is None:
        return "—"
    return valor.strftime("%d/%m/%Y")


STATUS_LABELS = {
    "pendente": "Pendente",
    "hoje": "Para hoje",
    "em_dia": "Em dia",
    "sem_registro": "Sem registro",
}

STATUS_CLASSES = {
    "pendente": "status-pendente",
    "hoje": "status-hoje",
    "em_dia": "status-emdia",
    "sem_registro": "status-semregistro",
}


@app.context_processor
def injetar_utilitarios():
    """Disponibiliza funções/dicionários úteis em todos os templates."""
    return {
        "status_labels": STATUS_LABELS,
        "status_classes": STATUS_CLASSES,
        "hoje": date.today(),
    }


def extensao_permitida(nome_arquivo):
    return (
        "." in nome_arquivo
        and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS
    )


def salvar_foto(arquivo):
    """
    Salva a foto enviada pelo usuário em static/img/uploads com um nome
    único (evita conflitos entre arquivos de mesmo nome) e devolve o nome
    do arquivo salvo, ou None se nenhum arquivo válido foi enviado.
    """
    if not arquivo or arquivo.filename == "":
        return None
    if not extensao_permitida(arquivo.filename):
        flash("Formato de imagem não suportado. Use PNG, JPG, JPEG, WEBP ou GIF.", "erro")
        return None

    extensao = arquivo.filename.rsplit(".", 1)[1].lower()
    nome_seguro = f"{uuid4().hex}.{extensao}"
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    arquivo.save(os.path.join(app.config["UPLOAD_FOLDER"], nome_seguro))
    return nome_seguro


def remover_foto(nome_arquivo):
    """Remove um arquivo de foto do disco, se existir."""
    if not nome_arquivo:
        return
    caminho = os.path.join(app.config["UPLOAD_FOLDER"], secure_filename(nome_arquivo))
    if os.path.exists(caminho):
        os.remove(caminho)


def parse_data(valor_str):
    """Converte uma string 'YYYY-MM-DD' (vinda de <input type=date>) em date."""
    if not valor_str:
        return None
    try:
        return datetime.strptime(valor_str, "%Y-%m-%d").date()
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------------------------

@app.route("/")
def dashboard():
    plantas = Planta.query.all()

    total_plantas = len(plantas)
    cuidados_pendentes = sum(1 for p in plantas if p.status_rega == "pendente")

    # Regas previstas para os próximos 7 dias (incluindo hoje), que ainda não estão atrasadas
    proximos_dias = sum(
        1 for p in plantas
        if p.dias_para_proxima_rega is not None and 0 <= p.dias_para_proxima_rega <= 7
    )

    total_cuidados_realizados = RegistroRega.query.count() + RegistroAdubacao.query.count()

    # Próximos cuidados: plantas pendentes ou para hoje, ordenadas pela mais urgente,
    # seguidas das plantas "em dia" mais próximas da próxima rega.
    plantas_com_previsao = [p for p in plantas if p.proxima_rega is not None]
    proximos_cuidados = sorted(plantas_com_previsao, key=lambda p: p.proxima_rega)[:6]

    plantas_recentes = (
        Planta.query.order_by(Planta.data_cadastro.desc(), Planta.id.desc()).limit(5).all()
    )

    return render_template(
        "dashboard.html",
        total_plantas=total_plantas,
        cuidados_pendentes=cuidados_pendentes,
        proximos_dias=proximos_dias,
        total_cuidados_realizados=total_cuidados_realizados,
        proximos_cuidados=proximos_cuidados,
        plantas_recentes=plantas_recentes,
    )


# ---------------------------------------------------------------------------
# MINHAS PLANTAS (CRUD)
# ---------------------------------------------------------------------------

@app.route("/plantas")
def listar_plantas():
    termo = request.args.get("q", "").strip()

    consulta = Planta.query
    if termo:
        consulta = consulta.filter(Planta.nome.ilike(f"%{termo}%"))

    plantas = consulta.order_by(Planta.nome.asc()).all()
    return render_template("plantas.html", plantas=plantas, termo=termo)


@app.route("/plantas/<int:planta_id>")
def detalhe_planta(planta_id):
    planta = Planta.query.get_or_404(planta_id)

    # Une os registros de rega e adubação dessa planta em uma única linha do tempo
    eventos = []
    for r in planta.regas:
        eventos.append({"tipo": "rega", "data": r.data_rega, "observacoes": r.observacoes})
    for a in planta.adubacoes:
        eventos.append({
            "tipo": "adubacao",
            "data": a.data_adubacao,
            "observacoes": a.observacoes,
            "tipo_fertilizante": a.tipo_fertilizante,
        })
    eventos.sort(key=lambda e: e["data"], reverse=True)

    return render_template("detalhe_planta.html", planta=planta, eventos=eventos)


@app.route("/plantas/nova", methods=["GET", "POST"])
def cadastrar_planta():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        especie = request.form.get("especie", "").strip()
        intervalo_rega = request.form.get("intervalo_rega", "").strip()
        ultima_rega = parse_data(request.form.get("ultima_rega", ""))
        observacoes = request.form.get("observacoes", "").strip()

        erros = []
        if not nome:
            erros.append("O nome da planta é obrigatório.")
        if not intervalo_rega or not intervalo_rega.isdigit() or int(intervalo_rega) <= 0:
            erros.append("Informe um intervalo de rega válido (número de dias maior que zero).")

        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("cadastro_planta.html", form=request.form)

        nome_foto = salvar_foto(request.files.get("foto"))

        nova_planta = Planta(
            nome=nome,
            especie=especie or None,
            data_cadastro=date.today(),
            intervalo_rega=int(intervalo_rega),
            ultima_rega=ultima_rega,
            observacoes=observacoes or None,
            foto=nome_foto,
        )
        db.session.add(nova_planta)
        db.session.commit()

        # Se já foi informada uma última rega, registra também no histórico
        if ultima_rega:
            db.session.add(RegistroRega(planta_id=nova_planta.id, data_rega=ultima_rega))
            db.session.commit()

        flash(f'Planta "{nova_planta.nome}" cadastrada com sucesso!', "sucesso")
        return redirect(url_for("listar_plantas"))

    return render_template("cadastro_planta.html", form={})


@app.route("/plantas/<int:planta_id>/editar", methods=["GET", "POST"])
def editar_planta(planta_id):
    planta = Planta.query.get_or_404(planta_id)

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        especie = request.form.get("especie", "").strip()
        intervalo_rega = request.form.get("intervalo_rega", "").strip()
        ultima_rega = parse_data(request.form.get("ultima_rega", ""))
        observacoes = request.form.get("observacoes", "").strip()
        remover_foto_atual = request.form.get("remover_foto") == "on"

        erros = []
        if not nome:
            erros.append("O nome da planta é obrigatório.")
        if not intervalo_rega or not intervalo_rega.isdigit() or int(intervalo_rega) <= 0:
            erros.append("Informe um intervalo de rega válido (número de dias maior que zero).")

        if erros:
            for erro in erros:
                flash(erro, "erro")
            return render_template("editar_planta.html", planta=planta)

        novo_arquivo = request.files.get("foto")
        if novo_arquivo and novo_arquivo.filename:
            nome_foto = salvar_foto(novo_arquivo)
            if nome_foto:
                remover_foto(planta.foto)
                planta.foto = nome_foto
        elif remover_foto_atual:
            remover_foto(planta.foto)
            planta.foto = None

        planta.nome = nome
        planta.especie = especie or None
        planta.intervalo_rega = int(intervalo_rega)
        planta.ultima_rega = ultima_rega
        planta.observacoes = observacoes or None

        db.session.commit()
        flash(f'Planta "{planta.nome}" atualizada com sucesso!', "sucesso")
        return redirect(url_for("listar_plantas"))

    return render_template("editar_planta.html", planta=planta)


@app.route("/plantas/<int:planta_id>/excluir", methods=["POST"])
def excluir_planta(planta_id):
    planta = Planta.query.get_or_404(planta_id)
    nome = planta.nome
    remover_foto(planta.foto)
    db.session.delete(planta)  # cascade remove os registros de rega/adubação relacionados
    db.session.commit()
    flash(f'Planta "{nome}" excluída com sucesso.', "sucesso")
    return redirect(url_for("listar_plantas"))


# ---------------------------------------------------------------------------
# AGENDA DE CUIDADOS (rega e adubação)
# ---------------------------------------------------------------------------

@app.route("/agenda")
def agenda():
    plantas = Planta.query.order_by(Planta.nome.asc()).all()

    pendentes = [p for p in plantas if p.status_rega == "pendente"]
    hoje_lista = [p for p in plantas if p.status_rega == "hoje"]
    em_dia = [p for p in plantas if p.status_rega == "em_dia"]
    sem_registro = [p for p in plantas if p.status_rega == "sem_registro"]

    # Ordena cada grupo pela data prevista (mais urgente primeiro)
    pendentes.sort(key=lambda p: p.proxima_rega)
    em_dia.sort(key=lambda p: p.proxima_rega)

    return render_template(
        "agenda.html",
        pendentes=pendentes,
        hoje_lista=hoje_lista,
        em_dia=em_dia,
        sem_registro=sem_registro,
        plantas=plantas,
    )


@app.route("/agenda/regar/<int:planta_id>", methods=["POST"])
def registrar_rega(planta_id):
    planta = Planta.query.get_or_404(planta_id)

    data_rega = parse_data(request.form.get("data_rega", "")) or date.today()
    observacoes = request.form.get("observacoes", "").strip()

    registro = RegistroRega(planta_id=planta.id, data_rega=data_rega, observacoes=observacoes or None)
    db.session.add(registro)

    # Atualiza a planta apenas se esta for a rega mais recente registrada
    if planta.ultima_rega is None or data_rega >= planta.ultima_rega:
        planta.ultima_rega = data_rega

    db.session.commit()
    flash(f'Rega de "{planta.nome}" registrada! Próxima prevista para {formatar_data_br(planta.proxima_rega)}.', "sucesso")
    return redirect(request.referrer or url_for("agenda"))


@app.route("/agenda/adubar", methods=["POST"])
def registrar_adubacao():
    planta_id = request.form.get("planta_id", "")
    data_adubacao = parse_data(request.form.get("data_adubacao", "")) or date.today()
    tipo_fertilizante = request.form.get("tipo_fertilizante", "").strip()
    observacoes = request.form.get("observacoes", "").strip()

    if not planta_id or not planta_id.isdigit():
        flash("Selecione uma planta válida para registrar a adubação.", "erro")
        return redirect(url_for("agenda"))

    planta = Planta.query.get_or_404(int(planta_id))

    registro = RegistroAdubacao(
        planta_id=planta.id,
        data_adubacao=data_adubacao,
        tipo_fertilizante=tipo_fertilizante or None,
        observacoes=observacoes or None,
    )
    db.session.add(registro)
    db.session.commit()

    flash(f'Adubação de "{planta.nome}" registrada com sucesso!', "sucesso")
    return redirect(request.referrer or url_for("agenda"))


# ---------------------------------------------------------------------------
# HISTÓRICO DE CUIDADOS
# ---------------------------------------------------------------------------

@app.route("/historico")
def historico():
    planta_id = request.args.get("planta_id", "")
    tipo = request.args.get("tipo", "")
    data_inicio = parse_data(request.args.get("data_inicio", ""))
    data_fim = parse_data(request.args.get("data_fim", ""))

    consulta_regas = RegistroRega.query
    consulta_adubacoes = RegistroAdubacao.query

    if planta_id and planta_id.isdigit():
        consulta_regas = consulta_regas.filter_by(planta_id=int(planta_id))
        consulta_adubacoes = consulta_adubacoes.filter_by(planta_id=int(planta_id))

    if data_inicio:
        consulta_regas = consulta_regas.filter(RegistroRega.data_rega >= data_inicio)
        consulta_adubacoes = consulta_adubacoes.filter(RegistroAdubacao.data_adubacao >= data_inicio)

    if data_fim:
        consulta_regas = consulta_regas.filter(RegistroRega.data_rega <= data_fim)
        consulta_adubacoes = consulta_adubacoes.filter(RegistroAdubacao.data_adubacao <= data_fim)

    eventos = []

    if tipo in ("", "rega"):
        for r in consulta_regas.all():
            eventos.append({
                "tipo": "rega",
                "data": r.data_rega,
                "planta": r.planta,
                "observacoes": r.observacoes,
                "detalhe": None,
            })

    if tipo in ("", "adubacao"):
        for a in consulta_adubacoes.all():
            eventos.append({
                "tipo": "adubacao",
                "data": a.data_adubacao,
                "planta": a.planta,
                "observacoes": a.observacoes,
                "detalhe": a.tipo_fertilizante,
            })

    eventos.sort(key=lambda e: e["data"], reverse=True)

    todas_plantas = Planta.query.order_by(Planta.nome.asc()).all()

    return render_template(
        "historico.html",
        eventos=eventos,
        todas_plantas=todas_plantas,
        filtro_planta_id=planta_id,
        filtro_tipo=tipo,
        filtro_data_inicio=request.args.get("data_inicio", ""),
        filtro_data_fim=request.args.get("data_fim", ""),
    )


# ---------------------------------------------------------------------------
# Inicialização do banco de dados
# ---------------------------------------------------------------------------

with app.app_context():
    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
