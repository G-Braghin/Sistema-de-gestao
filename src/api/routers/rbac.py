from http import HTTPStatus

from fastapi import APIRouter, HTTPException

from src.api.dependencies.services import RbacServiceDep
from src.api.schemas.rbac import PapelCriar, PapelResponse

router = APIRouter(prefix='/rbac', tags=['rbac'])


@router.post(
    '/criar/papel', response_model=PapelResponse, status_code=HTTPStatus.CREATED
)
def criar_papel(papel: PapelCriar, service: RbacServiceDep):
    try:
        papel_novo = service.criar_papel(
            papel.nome, papel.descricao, papel.codigos_permissoes
        )

        return papel_novo
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
