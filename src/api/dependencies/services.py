from typing import Annotated

from fastapi import Depends

from src.api.dependencies.repositories import (
    ClienteRepositoryDep,
    MovimentacaoRepositoryDep,
    ProdutoRepositoryDep,
    RbacRepositoryDep,
    UsuarioRepositoryDep,
    VendaRepositoryDep,
)
from src.services.autenticacao import AutenticacaoService
from src.services.cliente import ClienteService
from src.services.estoque import EstoqueService
from src.services.hierarquia import HierarquiaService
from src.services.produto import ProdutoService
from src.services.rbac import RbacService
from src.services.usuario import UsuarioService
from src.services.venda import VendaService


def get_autenticacao_service(
    repository: UsuarioRepositoryDep,
):

    return AutenticacaoService(repository)


AutenticacaoServiceDep = Annotated[
    AutenticacaoService,
    Depends(get_autenticacao_service),
]


def get_hierarquia_service():
    return HierarquiaService()


HierarquiaServiceDep = Annotated[
    HierarquiaService,
    Depends(get_hierarquia_service),
]


def get_usuario_service(
    repository: UsuarioRepositoryDep,
    auth: AutenticacaoServiceDep,
    rbac_repo: RbacRepositoryDep,
    hierarquia: HierarquiaServiceDep,
):

    return UsuarioService(repository, auth, rbac_repo, hierarquia)


UsuarioServiceDep = Annotated[
    UsuarioService,
    Depends(get_usuario_service),
]


def get_cliente_service(
    repository: ClienteRepositoryDep,
):

    return ClienteService(repository)


ClienteServiceDep = Annotated[ClienteService, Depends(get_cliente_service)]


def get_produto_service(
    repository: ProdutoRepositoryDep,
):

    return ProdutoService(repository)


ProdutoServiceDep = Annotated[ProdutoService, Depends(get_produto_service)]


def get_estoque_service(
    mov_repository: MovimentacaoRepositoryDep,
    prod_repository: ProdutoRepositoryDep,
):

    return EstoqueService(prod_repository, mov_repository)


EstoqueServiceDep = Annotated[EstoqueService, Depends(get_estoque_service)]


def get_venda_service(
    venda_repo: VendaRepositoryDep,
    produto_repo: ProdutoRepositoryDep,
    cliente_repo: ClienteRepositoryDep,
    estoque_serv: EstoqueServiceDep,
):

    return VendaService(venda_repo, produto_repo, cliente_repo, estoque_serv)


VendaServiceDep = Annotated[VendaService, Depends(get_venda_service)]


def get_rbac_service(rbac_repo: RbacRepositoryDep, hierarquia: HierarquiaServiceDep):

    return RbacService(rbac_repo, hierarquia)


RbacServiceDep = Annotated[RbacService, Depends(get_rbac_service)]
