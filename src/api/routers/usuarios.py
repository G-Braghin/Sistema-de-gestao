from http import HTTPStatus
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from pydantic import PositiveInt

from src.api.dependencies.seguranca import UsuarioLogado, solicitar_permissao
from src.api.dependencies.services import UsuarioServiceDep
from src.api.schemas.common import AtualizarStatus, Mensagem
from src.api.schemas.usuario import (
    AtualizarSenha,
    FiltroListarUsuario,
    ResetarSenha,
    UsuarioAtualizarPapel,
    UsuarioCadastro,
    UsuarioDetalhes,
    UsuarioLista,
    UsuarioPerfil,
    UsuarioPublico,
)
from src.enums import PermissaoCodigo
from src.models import Usuario

router = APIRouter(prefix='/usuarios', tags=['usuarios'])


# Conta usuario
@router.get('/me', response_model=UsuarioPerfil)
def dados_usuario_logado(usuario_logado: UsuarioLogado) -> dict[str, Any]:
    cod_permissoes = sorted({
        perm.codigo for papel in usuario_logado.papeis for perm in papel.permissoes
    })

    return {
        'id': usuario_logado.id,
        'nome': usuario_logado.nome,
        'papeis': usuario_logado.papeis,
        'permissoes': cod_permissoes,
    }


@router.patch(
    '/senha',
    response_model=Mensagem,
)
def atualizar_propria_senha(
    usuario_logado: UsuarioLogado,
    dados_senha: AtualizarSenha,
    service: UsuarioServiceDep,
) -> dict[str, str]:
    service.atualizar_senha_usuario(
        usuario_logado, dados_senha.senha_atual, dados_senha.nova_senha
    )

    return {'mensagem': 'Senha atualizada com sucesso.'}


# Gerenciamento de usuarios
@router.post(
    '',
    response_model=UsuarioPublico,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.USUARIO_CRIAR.value))],
)
def cadastrar_usuario(
    usuario_logado: UsuarioLogado,
    dados_cadastro: UsuarioCadastro,
    service: UsuarioServiceDep,
) -> Usuario:
    novo_usuario = service.cadastrar_usuario(
        usuario_logado,
        dados_cadastro.nome,
        dados_cadastro.senha,
        dados_cadastro.papeis_ids,
    )

    return novo_usuario


@router.get(
    '',
    response_model=UsuarioLista,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.USUARIO_LISTAR.value))],
)
def listar_usuario(
    usuario_logado: UsuarioLogado,
    filtro_usuario: Annotated[FiltroListarUsuario, Query()],
    service: UsuarioServiceDep,
) -> dict[str, list]:
    usuarios = service.listar_usuarios(usuario_logado, filtro_usuario.ativo)

    return {'usuarios': usuarios}


@router.get(
    '/{id_usuario}',
    response_model=UsuarioDetalhes,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.USUARIO_VISUALIZAR.value))
    ],
)
def buscar_usuario(
    usuario_logado: UsuarioLogado, id_usuario: PositiveInt, service: UsuarioServiceDep
) -> Usuario:
    usuario = service.buscar_usuario_detalhes(usuario_logado, id_usuario)

    return usuario


@router.patch(
    '/{id_usuario}/senha',
    response_model=Mensagem,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.USUARIO_RESETAR_SENHA.value))
    ],
)
def resetar_senha(
    usuario_logado: UsuarioLogado,
    id_usuario: PositiveInt,
    dados: ResetarSenha,
    service: UsuarioServiceDep,
) -> dict[str, str]:
    usuario = service.resetar_senha(usuario_logado, id_usuario, dados.nova_senha)

    return {'mensagem': f'Senha de {usuario.nome} redefinida com sucesso.'}


@router.patch(
    '/{id_usuario}/status',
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

    usuario = service.atualizar_status(usuario_logado, id_usuario, dados.ativo)
    status = 'ativado' if usuario.ativo else 'desativado'

    return {'mensagem': f'Usuário {usuario.nome} {status} com sucesso.'}


@router.put(
    '/{id_usuario}/papeis',
    response_model=Mensagem,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.PAPEL_ATRIBUIR.value))],
)
def atribuir_papeis(
    usuario_logado: UsuarioLogado,
    id_usuario: PositiveInt,
    dados: UsuarioAtualizarPapel,
    service: UsuarioServiceDep,
) -> dict[str, str]:
    usuario = service.atribuir_papel(usuario_logado, id_usuario, dados.papeis_ids)

    return {'mensagem': f'Papel atribuído a {usuario.nome} com sucesso.'}
