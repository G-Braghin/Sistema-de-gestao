from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, Column, ForeignKey, Numeric, Table, func
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    MappedAsDataclass,
    mapped_column,
    relationship,
)

from src.enums import MotivoMovimentacao, StatusVenda, TipoMovimentacao


class Base(MappedAsDataclass, DeclarativeBase):
    pass


papel_permissoes = Table(
    'papel_permissoes',
    Base.metadata,
    Column('id_papel', ForeignKey('papeis.id', ondelete='CASCADE'), primary_key=True),
    Column(
        'id_permissao',
        ForeignKey('permissoes.id', ondelete='CASCADE'),
        primary_key=True,
        index=True,
    ),
)

papel_usuario = Table(
    'papel_usuarios',
    Base.metadata,
    Column(
        'id_usuario', ForeignKey('usuarios.id', ondelete='CASCADE'), primary_key=True
    ),
    Column(
        'id_papel',
        ForeignKey('papeis.id', ondelete='CASCADE'),
        primary_key=True,
        index=True,
    ),
)


class Usuario(Base):
    __tablename__ = 'usuarios'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    nome: Mapped[str]
    senha: Mapped[str]
    ativo: Mapped[bool] = mapped_column(default=True)
    protegido: Mapped[bool] = mapped_column(default=False)

    papeis: Mapped[list[Papel]] = relationship(
        secondary=papel_usuario,
        lazy='select',
        back_populates='usuarios',
        default_factory=list,
        passive_deletes=True,
    )


class Papel(Base):
    __tablename__ = 'papeis'

    __table_args__ = (
        CheckConstraint(
            'nivel >=1 AND nivel <=100', name='check_papeis_nivel_intervalo'
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    nome: Mapped[str] = mapped_column(unique=True)
    nivel: Mapped[int] = mapped_column(default=1)
    descricao: Mapped[str | None] = mapped_column(default=None)
    protegido: Mapped[bool] = mapped_column(default=False)

    usuarios: Mapped[list[Usuario]] = relationship(
        secondary=papel_usuario,
        lazy='select',
        back_populates='papeis',
        default_factory=list,
        passive_deletes=True,
    )

    permissoes: Mapped[list[Permissao]] = relationship(
        secondary=papel_permissoes,
        lazy='select',
        back_populates='papeis',
        default_factory=list,
        passive_deletes=True,
    )


class Permissao(Base):
    __tablename__ = 'permissoes'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    codigo: Mapped[str] = mapped_column(unique=True)
    descricao: Mapped[str | None] = mapped_column(default=None)

    papeis: Mapped[list[Papel]] = relationship(
        secondary=papel_permissoes,
        back_populates='permissoes',
        default_factory=list,
        passive_deletes=True,
    )


class Cliente(Base):
    __tablename__ = 'clientes'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    nome: Mapped[str]
    cpf: Mapped[str] = mapped_column(unique=True)
    telefone: Mapped[str | None] = mapped_column(default=None)
    endereco: Mapped[str | None] = mapped_column(default=None)
    ativo: Mapped[bool] = mapped_column(default=True)


class Produto(Base):
    __tablename__ = 'produtos'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    nome: Mapped[str]
    preco: Mapped[Decimal]
    quantidade: Mapped[int] = mapped_column(default=0)


class Movimentacao(Base):
    __tablename__ = 'movimentacoes'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    id_produto: Mapped[int] = mapped_column(ForeignKey('produtos.id'))
    id_usuario: Mapped[int] = mapped_column(ForeignKey('usuarios.id'))
    tipo_movimentacao: Mapped[TipoMovimentacao]
    motivo: Mapped[MotivoMovimentacao]
    quantidade: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), init=False)
    id_venda: Mapped[int | None] = mapped_column(ForeignKey('vendas.id'), default=None)


class Venda(Base):
    __tablename__ = 'vendas'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    id_cliente: Mapped[int] = mapped_column(ForeignKey('clientes.id'))
    id_usuario: Mapped[int] = mapped_column(ForeignKey('usuarios.id'))

    valor_total: Mapped[Decimal]
    status: Mapped[StatusVenda]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now(), init=False)

    itens: Mapped[list[VendaItens]] = relationship(
        cascade='all, delete-orphan', lazy='selectin'
    )


class VendaItens(Base):
    __tablename__ = 'venda_itens'

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    id_venda: Mapped[int] = mapped_column(ForeignKey('vendas.id'), init=False)
    id_produto: Mapped[int] = mapped_column(ForeignKey('produtos.id'))
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    quantidade: Mapped[int]

    @property
    def subtotal(self) -> Decimal:
        return self.preco_unitario * self.quantidade
