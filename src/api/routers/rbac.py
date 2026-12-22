from http import HTTPStatus

from fastapi import APIRouter, Depends
from pydantic import PositiveInt

from src.api.dependencies.seguranca import UsuarioLogado, solicitar_permissao
from src.api.dependencies.services import RbacServiceDep
from src.api.schemas.common import Mensagem
from src.api.schemas.rbac import (
    EditarPermissoes,
    PapelAtualizarInfo,
    PapelCriar,
    PapelDetalhes,
    PapelListar,
    PapelResponse,
    PermissaoListar,
)
from src.enums import PermissaoCodigo
from src.models import Papel, Permissao

router = APIRouter(prefix='/rbac', tags=['rbac'])


@router.post(
    '/papeis',
    response_model=PapelResponse,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR.value))],
)
def criar_papel(
    usuario_logado: UsuarioLogado, dados: PapelCriar, service: RbacServiceDep
) -> Papel:
    papel_novo = service.criar_papel(
        usuario_logado,
        dados.nome,
        dados.descricao,
        dados.nivel,
        dados.permissoes_ids,
    )

    return papel_novo


@router.get(
    '/papeis',
    response_model=PapelListar,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_LISTAR.value))],
)
def listar_papeis(
    usuario_logado: UsuarioLogado, service: RbacServiceDep
) -> list[Papel]:
    papeis = service.listar_papeis(usuario_logado)

    return {'papeis': papeis}


@router.get(
    '/permissoes',
    response_model=PermissaoListar,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_VISUALIZAR.value))],
)
def listar_permissoes(
    usuario_logado: UsuarioLogado, service: RbacServiceDep
) -> list[Permissao]:
    permissoes = service.listar_permissoes(usuario_logado)

    return {'permissoes': permissoes}


@router.get(
    '/papeis/{papel_id}',
    response_model=PapelDetalhes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_VISUALIZAR.value))],
)
def buscar_papel(
    usuario_logado: UsuarioLogado, papel_id: PositiveInt, service: RbacServiceDep
) -> Papel:
    papel = service.buscar_papel_detalhes(usuario_logado, papel_id)

    return papel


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
    papel = service.editar_info_papel(
        usuario_logado,
        papel_id,
        nome=dados.nome,
        descricao=dados.descricao,
        nivel=dados.nivel,
    )

    return papel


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
    papel = service.editar_permissoes(
        usuario_logado, papel_id, permissoes_ids=dados.permissoes_ids
    )

    return {'mensagem': f'Permissões de {papel.nome} alterada com sucesso.'}


@router.delete(
    '/papeis/{papel_id}',
    response_model=Mensagem,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_GERENCIAR.value))],
)
def deletar_papel(
    usuario_logado: UsuarioLogado, papel_id: PositiveInt, service: RbacServiceDep
) -> dict[str, str]:
    service.deletar_papel(usuario_logado, papel_id)

    return {'mensagem': 'Papel deletado com sucesso!'}
