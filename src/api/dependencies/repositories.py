from typing import Annotated

from fastapi import Depends

from src.api.dependencies.database import SessionDep
from src.repositories.cliente import ClienteRepository
from src.repositories.movimentacao import MovimentacaoRepository
from src.repositories.produto import ProdutoRepository
from src.repositories.rbac import RbacRepository
from src.repositories.usuario import UsuarioRepository
from src.repositories.venda import VendaRepository


def get_usuario_repository(session: SessionDep) -> UsuarioRepository:

    return UsuarioRepository(session)


UsuarioRepositoryDep = Annotated[UsuarioRepository, Depends(get_usuario_repository)]


def get_cliente_repository(session: SessionDep) -> ClienteRepository:

    return ClienteRepository(session)


ClienteRepositoryDep = Annotated[ClienteRepository, Depends(get_cliente_repository)]


def get_produto_repository(session: SessionDep) -> ProdutoRepository:

    return ProdutoRepository(session)


ProdutoRepositoryDep = Annotated[ProdutoRepository, Depends(get_produto_repository)]


def get_movimentacao_repository(session: SessionDep):

    return MovimentacaoRepository(session)


MovimentacaoRepositoryDep = Annotated[
    MovimentacaoRepository, Depends(get_movimentacao_repository)
]


def get_venda_repository(session: SessionDep):

    return VendaRepository(session)


VendaRepositoryDep = Annotated[VendaRepository, Depends(get_venda_repository)]


def get_rbac_repository(session: SessionDep):

    return RbacRepository(session)


RbacRepositoryDep = Annotated[RbacRepository, Depends(get_rbac_repository)]
