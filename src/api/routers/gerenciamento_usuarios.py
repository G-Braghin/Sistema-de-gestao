from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import PositiveInt

from src.api.dependencies.seguranca import UsuarioLogado, solicitar_permissao
from src.api.dependencies.services import UsuarioServiceDep
from src.api.schemas.common import AtualizarStatus, Mensagem
from src.api.schemas.usuario import (
    FiltroListarUsuario,
    ResetarSenha,
    UsuarioCadastro,
    UsuarioLista,
    UsuarioPublico,
)
from src.enums import PermissaoCodigo
from src.models import Usuario

router = APIRouter(prefix='/usuarios', tags=['Gerenciamento-Usuario'])


@router.post(
    '/cadastro',
    response_model=UsuarioPublico,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.USUARIO_CRIAR.value))],
)
def cadastrar_usuario(
    dados_cadastro: UsuarioCadastro,
    service: UsuarioServiceDep,
) -> Usuario:
    dados_dict = dados_cadastro.model_dump()
    usuario_db = Usuario(**dados_dict)
    novo_usuario = service.cadastrar_usuario(usuario_db)
    return novo_usuario


@router.get(
    '/listar',
    response_model=UsuarioLista,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.USUARIO_LISTAR.value))],
)
def listar_usuario(
    filtro_usuario: Annotated[FiltroListarUsuario, Query()],
    service: UsuarioServiceDep,
) -> dict[str, list]:
    usuarios = service.listar_usuarios(filtro_usuario.ativo)
    return {'usuarios': usuarios}


@router.patch(
    '/{id_usuario}/atualizar-status',
    response_model=Mensagem,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.USUARIO_ALTERAR_STATUS.value))
    ],
)
def atualizar_status(
    usuario_logado: UsuarioLogado,
    id_usuario: PositiveInt,
    dados: AtualizarStatus,
    service: UsuarioServiceDep,
) -> dict[str, str]:
    try:
        usuario = service.atualizar_status(usuario_logado, id_usuario, dados.ativo)
        status = 'ativado' if usuario.ativo else 'desativado'

        return {'mensagem': f'Usuario {usuario.nome} {status} com sucesso.'}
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
    '/{id_usuario}/resetar-senha',
    response_model=Mensagem,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.USUARIO_RESETAR_SENHA.value))
    ],
)
def resetar_senha(
    id_usuario: PositiveInt,
    dados: ResetarSenha,
    service: UsuarioServiceDep,
) -> dict[str, str]:
    try:
        usuario = service.resetar_senha(id_usuario, dados.nova_senha)
        return {'mensagem': f'Senha de {usuario.nome} redefinida com sucesso.'}
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro
