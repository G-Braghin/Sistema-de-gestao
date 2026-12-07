from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException
from pydantic import PositiveInt

from src.api.dependencies.seguranca import solicitar_permissao
from src.api.dependencies.services import ProdutoServiceDep
from src.api.schemas.produto import (
    ListarProdutos,
    ProdutoAtualizar,
    ProdutoCadastro,
    ProdutoInfo,
)
from src.enums import PermissaoCodigo
from src.models import Produto

router = APIRouter(prefix='/produtos', tags=['produtos'])


@router.post(
    '/cadastro',
    response_model=ProdutoInfo,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PRODUTO_CRIAR.value))],
)
def cadastrar_produto(dados: ProdutoCadastro, service: ProdutoServiceDep) -> Produto:
    produto = service.cadastrar_produto(dados.nome, dados.preco)
    return produto


@router.patch(
    '/{id_produto}/atualizar',
    response_model=ProdutoInfo,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PRODUTO_EDITAR.value))],
)
def atualizar_info(
    id_produto: PositiveInt,
    dados: ProdutoAtualizar,
    service: ProdutoServiceDep,
) -> Produto:
    try:
        produto = service.atualizar(id_produto, nome=dados.nome, preco=dados.preco)
        return produto
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro


@router.get(
    '/listar',
    response_model=ListarProdutos,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PRODUTO_LISTAR.value))],
)
def listar_produto(service: ProdutoServiceDep) -> dict[str, list[Produto]]:
    produtos = service.listar_produtos()
    return {'produtos': produtos}
