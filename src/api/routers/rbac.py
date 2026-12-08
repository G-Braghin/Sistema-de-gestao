from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException
from pydantic import PositiveInt

from src.api.dependencies.seguranca import solicitar_permissao
from src.api.dependencies.services import RbacServiceDep
from src.api.schemas.rbac import PapelCriar, PapelDetalhes, PapelResponse
from src.enums import PermissaoCodigo
from src.models import Papel

router = APIRouter(prefix='/rbac', tags=['Papeis-e-Permissoes'])


@router.post(
    '/criar/papel',
    response_model=PapelResponse,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR))],
)
def criar_papel(papel: PapelCriar, service: RbacServiceDep) -> Papel:
    try:
        papel_novo = service.criar_papel(
            papel.nome, papel.descricao, papel.codigos_permissoes
        )
        return papel_novo
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro


@router.get(
    '/papel/listar',
    response_model=list[PapelResponse],
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_LISTAR.value))],
)
def listar_papeis(service: RbacServiceDep):
    papeis = service.listar_papeis()
    return papeis


@router.get(
    '/papel/buscar/{papel_id}',
    response_model=PapelDetalhes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_VISUALIZAR.value))],
)
def buscar_papel(papel_id: PositiveInt, service: RbacServiceDep):
    try:
        papel = service.buscar_papel_detalhes(papel_id)
        return papel
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
