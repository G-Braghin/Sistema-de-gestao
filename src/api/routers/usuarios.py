from http import HTTPStatus

from fastapi import APIRouter, HTTPException

from src.api.dependencies.seguranca import UsuarioLogado
from src.api.dependencies.services import UsuarioServiceDep
from src.api.schemas.common import Mensagem
from src.api.schemas.usuario import AtualizarSenha

router = APIRouter(prefix='/usuarios', tags=['usuarios'])


@router.patch(
    '/atualizar-senha',
    response_model=Mensagem,
)
def atualizar_propria_senha(
    usuario_logado: UsuarioLogado,
    dados_senha: AtualizarSenha,
    service: UsuarioServiceDep,
) -> dict[str, str]:
    try:
        service.atualizar_senha_usuario(
            usuario_logado, dados_senha.senha_atual, dados_senha.nova_senha
        )
        return {'mensagem': 'Senha atualizada com sucesso.'}
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.BAD_REQUEST, detail=str(erro)
        ) from erro
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro
    except PermissionError as erro:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN, detail=str(erro)
        ) from erro
