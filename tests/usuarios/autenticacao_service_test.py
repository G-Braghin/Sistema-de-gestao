import pytest

from src.core.exceptions import AuthenticationError, PermissionDeniedError
from tests.usuarios.conftest import usuario_criar


def test_gerar_e_verificar_senha(user_auth):
    senha_hash = user_auth.gerar_senha_hash('senha-segura')

    assert senha_hash != 'senha-segura'
    assert user_auth.verificar_senha('senha-segura', senha_hash)
    assert not user_auth.verificar_senha('senha-incorreta', senha_hash)


def test_autenticar_usuario_ativo(user_auth, user_repository_mock, usuario):
    user_repository_mock.buscar_por_id.return_value = usuario

    resultado = user_auth.autenticar(usuario.id, usuario.senha_limpa)

    assert resultado is usuario


@pytest.mark.parametrize(
    ('usuario_existe', 'senha'),
    [
        (False, 'senha-atual'),
        (True, 'senha-incorreta'),
    ],
)
def test_autenticar_rejeita_credenciais_invalidas(
    user_auth, user_repository_mock, usuario, usuario_existe, senha
):
    user_repository_mock.buscar_por_id.return_value = (
        usuario if usuario_existe else None
    )

    id_usuario = usuario.id if usuario_existe else usuario.id + 999

    with pytest.raises(AuthenticationError, match='ID ou Senha Invalidos'):
        user_auth.autenticar(id_usuario, senha)

    user_repository_mock.buscar_por_id.assert_called_once()


def test_nao_autenticar_usuario_inativo(user_auth, user_repository_mock):
    usuario = usuario_criar(ativo=False)
    usuario.id = 19

    user_repository_mock.buscar_por_id.return_value = usuario

    with pytest.raises(PermissionDeniedError, match='Usuário inativo'):
        user_auth.autenticar(usuario.id, usuario.senha_limpa)
