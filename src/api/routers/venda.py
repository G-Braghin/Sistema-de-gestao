from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import PositiveInt

from src.api.dependencies.seguranca import UsuarioLogado, solicitar_permissao
from src.api.dependencies.services import VendaServiceDep
from src.api.schemas.venda import (
    VendaCriar,
    VendaLista,
    VendaResponse,
    VendaResumoFiltro,
)
from src.dtos.venda_resumo import VendaResumo
from src.enums import PermissaoCodigo
from src.models import Venda

router = APIRouter(prefix='/vendas', tags=['vendas'])


@router.post(
    '',
    response_model=VendaResponse,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.VENDA_CRIAR.value))],
)
def realizar_venda(
    usuario_logado: UsuarioLogado,
    dados: VendaCriar,
    service: VendaServiceDep,
) -> Venda:
    itens = [item.model_dump() for item in dados.itens]
    venda = service.realizar_venda(usuario_logado, dados.id_cliente, itens)

    return venda


@router.post(
    '/{id_venda}/cancelamento',
    response_model=VendaResponse,
    status_code=HTTPStatus.OK,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.VENDA_CANCELAR.value))],
)
def cancelar_venda(
    usuario_logado: UsuarioLogado, id_venda: PositiveInt, service: VendaServiceDep
) -> Venda:
    venda = service.cancelar_venda(usuario_logado, id_venda)

    return venda


@router.get(
    '',
    response_model=VendaLista,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.VENDA_LISTAR.value))],
)
def listar_resumo(
    filtros: Annotated[VendaResumoFiltro, Query()],
    service: VendaServiceDep,
) -> dict[str, list[VendaResumo]]:
    vendas = service.listar_resumo(
        filtros.status_venda,
        filtros.filtro_data,
        filtros.inicio_filtro,
        filtros.final_filtro,
    )

    return {'vendas': vendas}


@router.get(
    '/{id_venda}',
    response_model=VendaResponse,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.VENDA_VISUALIZAR.value))],
)
def listar_detalhe(id_venda: PositiveInt, service: VendaServiceDep) -> Venda:
    venda = service.listar_venda_itens(id_venda)

    return venda
