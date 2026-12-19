from fastapi import APIRouter

from src.api.dependencies.seguranca import UsuarioLogado
from src.api.dependencies.services import UsuarioServiceDep
from src.api.schemas.common import Mensagem
from src.api.schemas.usuario import AtualizarSenha

router = APIRouter(prefix='/usuarios', tags=['usuarios'])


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
