"""
models.py - Modelos de dados do PlantCare

Define as tabelas do banco de dados SQLite utilizando SQLAlchemy:
- Planta: informações cadastrais de cada planta
- RegistroRega: histórico de regas realizadas
- RegistroAdubacao: histórico de adubações realizadas
"""

from datetime import date, timedelta
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Planta(db.Model):
    """Representa uma planta cadastrada pelo usuário."""

    __tablename__ = "plantas"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    especie = db.Column(db.String(100), nullable=True)
    data_cadastro = db.Column(db.Date, nullable=False, default=date.today)
    intervalo_rega = db.Column(db.Integer, nullable=False)  # em dias
    ultima_rega = db.Column(db.Date, nullable=True)
    observacoes = db.Column(db.Text, nullable=True)
    foto = db.Column(db.String(255), nullable=True)  # nome do arquivo em static/img/uploads

    # Relacionamentos: ao excluir a planta, os registros relacionados são
    # excluídos automaticamente (cascade), evitando registros órfãos no banco.
    regas = db.relationship(
        "RegistroRega",
        backref="planta",
        cascade="all, delete-orphan",
        order_by="RegistroRega.data_rega.desc()",
    )
    adubacoes = db.relationship(
        "RegistroAdubacao",
        backref="planta",
        cascade="all, delete-orphan",
        order_by="RegistroAdubacao.data_adubacao.desc()",
    )

    @property
    def proxima_rega(self):
        """Calcula a data prevista da próxima rega: última rega + intervalo (dias)."""
        if self.ultima_rega is None:
            return None
        return self.ultima_rega + timedelta(days=self.intervalo_rega)

    @property
    def status_rega(self):
        """
        Situação atual da rega da planta:
        - 'sem_registro': a planta ainda não foi regada nenhuma vez
        - 'pendente'    : a data prevista já passou
        - 'hoje'        : a rega está prevista para hoje
        - 'em_dia'      : a próxima rega está prevista para o futuro
        """
        proxima = self.proxima_rega
        if proxima is None:
            return "sem_registro"

        hoje = date.today()
        if proxima < hoje:
            return "pendente"
        elif proxima == hoje:
            return "hoje"
        else:
            return "em_dia"

    @property
    def dias_para_proxima_rega(self):
        """Quantidade de dias até a próxima rega (negativo se já estiver atrasada)."""
        proxima = self.proxima_rega
        if proxima is None:
            return None
        return (proxima - date.today()).days


class RegistroRega(db.Model):
    """Representa um evento de rega realizado em uma planta."""

    __tablename__ = "registros_rega"

    id = db.Column(db.Integer, primary_key=True)
    planta_id = db.Column(db.Integer, db.ForeignKey("plantas.id"), nullable=False)
    data_rega = db.Column(db.Date, nullable=False, default=date.today)
    observacoes = db.Column(db.Text, nullable=True)


class RegistroAdubacao(db.Model):
    """Representa um evento de adubação realizado em uma planta."""

    __tablename__ = "registros_adubacao"

    id = db.Column(db.Integer, primary_key=True)
    planta_id = db.Column(db.Integer, db.ForeignKey("plantas.id"), nullable=False)
    data_adubacao = db.Column(db.Date, nullable=False, default=date.today)
    tipo_fertilizante = db.Column(db.String(100), nullable=True)
    observacoes = db.Column(db.Text, nullable=True)
