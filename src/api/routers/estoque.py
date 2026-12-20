from http import HTTPStatus

from fastapi import APIRouter, Depends
from pydantic import PositiveInt

from src.api.dependencies.seguranca import UsuarioLogado, solicitar_permissao
from src.api.dependencies.services import EstoqueServiceDep
from src.api.schemas.estoque import (
    ListarMovimentacao,
    ModificarEstoqueEntrada,
    ModificarEstoqueSaida,
    MovimentacaoEstoque,
)
from src.enums import PermissaoCodigo
from src.models import Movimentacao

router = APIRouter(prefix='/estoque', tags=['estoque'])


@router.post(
    '/produtos/{id_produto}/entradas',
    response_model=MovimentacaoEstoque,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.ESTOQUE_AJUSTAR.value))],
)
def entrada_estoque(
    usuario_logado: UsuarioLogado,
    id_produto: PositiveInt,
    dados: ModificarEstoqueEntrada,
    service: EstoqueServiceDep,
) -> Movimentacao:
    movimentacao = service.dar_entrada(
        usuario_logado, id_produto, dados.quantidade, dados.motivo
    )

    return movimentacao


@router.post(
    '/produtos/{id_produto}/saidas',
    response_model=MovimentacaoEstoque,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.ESTOQUE_AJUSTAR.value))],
)
def saida_estoque(
    usuario_logado: UsuarioLogado,
    id_produto: PositiveInt,
    dados: ModificarEstoqueSaida,
    service: EstoqueServiceDep,
) -> Movimentacao:
    movimentacao = service.dar_saida(
        usuario_logado, id_produto, dados.quantidade, dados.motivo
    )

    return movimentacao


@router.get(
    '/movimentacoes',
    response_model=ListarMovimentacao,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.MOVIMENTACAO_LISTAR.value))
    ],
)
def listar_movimentacao(service: EstoqueServiceDep) -> dict[str, list[Movimentacao]]:
    movimentacoes = service.listar_movimentacoes()

    return {'movimentacoes': movimentacoes}
