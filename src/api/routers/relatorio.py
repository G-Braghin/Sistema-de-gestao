from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response

from src.api.dependencies.seguranca import solicitar_permissao
from src.api.dependencies.services import EstoqueServiceDep, VendaServiceDep
from src.api.schemas.produto import ListarProdutos
from src.api.schemas.relatorio import (
    EstoqueFiltro,
    ListaProdutosVendidos,
    RelatorioData,
    RelatorioEstoqueRes,
    RelatorioVendaRes,
)
from src.dtos.produtos_vendidos_resumo import ProdutosVendidosResumo
from src.dtos.relatorio_estoque_resumo import RelatorioEstoqueResumo
from src.dtos.relatorio_venda_resumo import RelatorioVendaResumo
from src.enums import PermissaoCodigo
from src.models import Produto
from src.utils.exportacao_csv import (
    exportar_estoque_csv,
    exportar_produtos_vendidos_csv,
    exportar_resumo_vendas_csv,
)

router = APIRouter(prefix='/relatorios', tags=['relatorios'])


@router.get(
    '/vendas/resumo',
    response_model=RelatorioVendaRes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_LISTAR.value))],
)
def relatorio_resumo_venda(
    data: Annotated[RelatorioData, Query()],
    service: VendaServiceDep,
) -> RelatorioVendaResumo:
    relatorio = service.criar_resumo_relatorio(data.inicio, data.fim)
    return relatorio


@router.get(
    '/vendas/produtos-vendidos',
    response_model=ListaProdutosVendidos,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_LISTAR.value))],
)
def relatorio_produtos_mais_vendidos(
    data: Annotated[RelatorioData, Query()],
    service: VendaServiceDep,
) -> dict[str, list[ProdutosVendidosResumo]]:
    relatorios = service.relatorio_produtos(data.inicio, data.fim)
    return {'produtos': relatorios}


@router.get(
    '/estoque',
    response_model=RelatorioEstoqueRes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_LISTAR.value))],
)
def relatorio_estoque(service: EstoqueServiceDep) -> RelatorioEstoqueResumo:
    relatorio = service.relatorio_estoque()
    return relatorio


@router.get(
    '/estoque/baixo',
    response_model=ListarProdutos,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_LISTAR.value))],
)
def relatorio_estoque_baixo(
    filtro: Annotated[EstoqueFiltro, Query()],
    service: EstoqueServiceDep,
) -> dict[str, list[Produto]]:
    relatorio = service.relatorio_estoque_baixo(filtro.limite)
    return {'produtos': relatorio}


@router.get(
    '/vendas/resumo/exportar',
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_EXPORTAR.value))
    ],
)
def exportar_venda_resumo(
    data: Annotated[RelatorioData, Query()],
    service: VendaServiceDep,
) -> Response:
    relatorio = service.criar_resumo_relatorio(data.inicio, data.fim)
    conteudo = exportar_resumo_vendas_csv(relatorio)
    return Response(
        content='\ufeff' + conteudo,
        media_type='text/csv',
        headers={'Content-Disposition': ('attachment; filename="resumo_vendas.csv"')},
    )


@router.get(
    '/vendas/produtos-vendidos/exportar',
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_EXPORTAR.value))
    ],
)
def exportar_produtos_vendidos(
    data: Annotated[RelatorioData, Query()],
    service: VendaServiceDep,
) -> Response:
    relatorios = service.relatorio_produtos(data.inicio, data.fim)
    conteudo = exportar_produtos_vendidos_csv(relatorios)
    return Response(
        content='\ufeff' + conteudo,
        media_type='text/csv',
        headers={
            'Content-Disposition': ('attachment; filename="produtos_vendidos.csv"')
        },
    )


@router.get(
    '/estoque/exportar',
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.RELATORIO_EXPORTAR.value))
    ],
)
def exportar_relatorio_estoque(
    service: EstoqueServiceDep,
) -> Response:
    relatorios = service.relatorio_estoque()
    conteudo = exportar_estoque_csv(relatorios)
    return Response(
        content='\ufeff' + conteudo,
        media_type='text/csv',
        headers={
            'Content-Disposition': ('attachment; filename="relatorio_estoque.csv"')
        },
    )
