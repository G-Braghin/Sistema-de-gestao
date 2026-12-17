from http import HTTPStatus

from fastapi import APIRouter, Depends, HTTPException
from pydantic import PositiveInt

from src.api.dependencies.seguranca import UsuarioLogado, solicitar_permissao
from src.api.dependencies.services import RbacServiceDep
from src.api.schemas.common import Mensagem
from src.api.schemas.rbac import (
    EditarPermissoes,
    PapelAtualizarInfo,
    PapelCriar,
    PapelDetalhes,
    PapelResponse,
)
from src.enums import PermissaoCodigo
from src.models import Papel

router = APIRouter(prefix='/rbac', tags=['Papeis-e-Permissoes'])


@router.post(
    '/papeis',
    response_model=PapelResponse,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR))],
)
def criar_papel(
    usuario_logado: UsuarioLogado, dados: PapelCriar, service: RbacServiceDep
) -> Papel:
    try:
        papel_novo = service.criar_papel(
            usuario_logado,
            dados.nome,
            dados.descricao,
            dados.nivel,
            dados.permissoes_ids,
        )
        return papel_novo
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro


@router.get(
    '/papeis',
    response_model=list[PapelResponse],
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_LISTAR.value))],
)
def listar_papeis(
    usuario_logado: UsuarioLogado, service: RbacServiceDep
) -> list[Papel]:
    papeis = service.listar_papeis(usuario_logado)
    return papeis


@router.get(
    '/papeis/{papel_id}',
    response_model=PapelDetalhes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_VISUALIZAR.value))],
)
def buscar_papel(
    usuario_logado: UsuarioLogado, papel_id: PositiveInt, service: RbacServiceDep
) -> Papel:
    try:
        papel = service.buscar_papel_detalhes(usuario_logado, papel_id)
        return papel
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro


@router.delete(
    '/papeis/{papel_id}',
    response_model=Mensagem,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR.value))],
)
def deletar_papel(
    usuario_logado: UsuarioLogado, papel_id: PositiveInt, service: RbacServiceDep
) -> dict[str, str]:
    try:
        service.deletar_papel(usuario_logado, papel_id)
        return {'mensagem': 'Papel deletado com sucesso!'}
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro


@router.put(
    '/papeis/{papel_id}/permissoes',
    response_model=Mensagem,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR.value))],
)
def editar_permissoes(
    usuario_logado: UsuarioLogado,
    papel_id: PositiveInt,
    dados: EditarPermissoes,
    service: RbacServiceDep,
) -> dict[str, str]:
    try:
        papel = service.editar_permissoes(
            usuario_logado, papel_id, permissoes_ids=dados.permissoes_ids
        )

        return {'mensagem': f'Permissoes de {papel.nome} alterada com sucesso.'}
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro


@router.patch(
    '/papeis/{papel_id}',
    response_model=PapelResponse,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR.value))],
)
def editar_informacoes(
    usuario_logado: UsuarioLogado,
    papel_id: PositiveInt,
    dados: PapelAtualizarInfo,
    service: RbacServiceDep,
) -> Papel:
    try:
        papel = service.editar_info_papel(
            usuario_logado,
            papel_id,
            nome=dados.nome,
            descricao=dados.descricao,
            nivel=dados.nivel,
        )
        return papel
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro
