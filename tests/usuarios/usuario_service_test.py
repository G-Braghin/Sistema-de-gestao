import pytest

from src.models import Papel, Usuario
from tests.usuarios.conftest import UserFactory


def test_cadastrar_usuario_service(
    user_service, user_repository_mock, user_auth_mock, usuario
):
    user_auth_mock.gerar_senha_hash.return_value = 'senha-hash'
    user_repository_mock.criar.return_value = usuario

    resultado = user_service.cadastrar_usuario(usuario)

    assert resultado.id == usuario.id
    assert resultado.nome == usuario.nome
    assert resultado.senha == 'senha-hash'
    user_repository_mock.criar.assert_called_once_with(usuario)


def test_resetar_senha_de_funcionario(
    user_service, user_auth_mock, user_repository_mock, usuario
):
    user_repository_mock.buscar_por_id.return_value = usuario
    user_repository_mock.atualizar.return_value = usuario
    hash_fake = 'novo-hash-criptografado-fake'
    user_auth_mock.gerar_senha_hash.return_value = hash_fake

    resultado = user_service.resetar_senha(usuario.id, 'nova-senha')

    assert resultado.id == usuario.id
    assert usuario.senha == hash_fake
    user_auth_mock.gerar_senha_hash.assert_called_once_with('nova-senha')
    user_repository_mock.atualizar.assert_called_once_with(usuario)


def test_resetar_senha_usuario_nao_encontrado_erro(user_service, user_repository_mock):
    user_repository_mock.buscar_por_id.return_value = None

    with pytest.raises(LookupError, match='Usuário com id 999999 não encontrado.'):
        user_service.resetar_senha(id_usuario_alvo=999999, nova_senha='nova_senha')


def test_nao_pode_resetar_senha_usuario_protegido(
    user_service, user_repository_mock, usuario
):
    usuario.protegido = True
    user_repository_mock.buscar_por_id.return_value = usuario

    with pytest.raises(PermissionError, match='Usuario protegido pelo sistema.'):
        user_service.resetar_senha(id_usuario_alvo=usuario.id, nova_senha='nova_senha')


@pytest.mark.parametrize(
    ('status_inicial', 'status_final'),
    [(True, False), (False, True)],
)
def test_atualizar_status_usuario(
    user_service, user_repository_mock, usuario, status_inicial, status_final
):
    responsavel = UserFactory.create()
    usuario.ativo = status_inicial
    user_repository_mock.buscar_por_id.return_value = usuario
    user_repository_mock.atualizar.return_value = usuario

    resultado = user_service.atualizar_status(responsavel, usuario.id, status_final)

    assert resultado is usuario
    assert resultado.ativo is status_final
    user_repository_mock.atualizar.assert_called_once_with(usuario)


def test_usuario_nao_pode_desativar_a_propria_conta(
    user_service, user_repository_mock, usuario
):
    user_repository_mock.buscar_por_id.return_value = usuario

    with pytest.raises(ValueError, match='desativar a própria conta'):
        user_service.atualizar_status(usuario, usuario.id, False)

    assert usuario.ativo is True
    user_repository_mock.atualizar.assert_not_called()


@pytest.mark.parametrize(
    ('status_inicial', 'status_solicitado', 'mensagem'),
    [
        (True, True, 'Usuario ja esta ativo'),
        (False, False, 'Usuario ja esta desativado'),
    ],
)
def test_atualizar_status_rejeita_status_inalterado(
    user_service,
    user_repository_mock,
    usuario,
    status_inicial,
    status_solicitado,
    mensagem,
):
    admin = UserFactory.create()
    usuario.ativo = status_solicitado

    user_repository_mock.buscar_por_id.return_value = usuario

    with pytest.raises(ValueError, match=mensagem):
        user_service.atualizar_status(admin, usuario.id, status_solicitado)

    assert usuario.ativo is status_inicial


def test_atualizar_status_usuario_nao_econtrado(user_service, user_repository_mock):
    admin = UserFactory.create()

    user_repository_mock.buscar_por_id.return_value = None

    with pytest.raises(LookupError, match='Usuário com id 999999 não encontrado.'):
        user_service.atualizar_status(admin, 999999, False)


def test_nao_pode_atualizar_status_usuario_protegido(
    user_service, user_repository_mock, usuario
):
    usuario.protegido = True
    admin = UserFactory.create()

    user_repository_mock.buscar_por_id.return_value = usuario

    with pytest.raises(PermissionError, match='Usuario protegido pelo sistema.'):
        user_service.atualizar_status(admin, usuario.id, False)


def test_atualizar_senha_usuario(
    user_service, user_repository_mock, user_auth_mock, usuario
):
    user_repository_mock.buscar_por_id.return_value = usuario
    user_auth_mock.verificar_senha.return_value = True

    user_service.atualizar_senha_usuario(
        usuario, usuario.senha_limpa, nova_senha='senha-nova'
    )

    user_repository_mock.atualizar.assert_called_once_with(usuario)


def test_atualizar_senha_rejeita_senha_atual_incorreta(
    user_service, user_repository_mock, user_auth_mock, usuario
):
    user_repository_mock.buscar_por_id.return_value = usuario
    user_auth_mock.verificar_senha.return_value = False

    with pytest.raises(ValueError, match='Senha atual incorreta'):
        user_service.atualizar_senha_usuario(usuario, 'senha-incorreta', 'senha-nova')


def test_atualizar_senha_rejeita_usuario_inexistente(
    user_service, user_repository_mock
):
    usuario = Usuario(nome='bob', senha='senha')
    user_repository_mock.buscar_por_id.return_value = None

    with pytest.raises(LookupError, match='Usuario nao encontrado'):
        user_service.atualizar_senha_usuario(usuario, 'senha-atual', 'senha-nova')


def test_atualizar_senha_rejeita_nova_senha_igual_a_atual(user_service, usuario):
    senha_hash_original = usuario.senha

    with pytest.raises(ValueError, match='A nova senha nao pode ser igual a atual'):
        user_service.atualizar_senha_usuario(usuario, 'senha-atual', 'senha-atual')
    assert usuario.senha == senha_hash_original


def test_usuario_desativado_nao_pode_atualizar_senha(
    user_service, user_repository_mock, usuario
):
    usuario.ativo = False

    user_repository_mock.buscar_por_id.return_value = usuario

    with pytest.raises(PermissionError, match='Usuario Desativado.'):
        user_service.atualizar_senha_usuario(usuario, 'senha_atual', 'nova_senha')


def test_listar_usuarios_service(user_service, user_repository_mock, usuario):
    user_repository_mock.listar.return_value = [usuario]

    resultado = user_service.listar_usuarios()

    assert usuario in resultado


def test_garantir_admin_se_admin_nao_existe(
    user_service, user_repository_mock, usuario
):
    user_repository_mock.existe_usuario_papel.return_value = False
    papel_admin = Papel(nome='Administrador', protegido=True)
    usuario.papeis = [papel_admin]
    usuario.protegido = True
    usuario.nome = 'admin'

    user_repository_mock.criar.return_value = usuario

    resultado = user_service.garantir_admin(papel_admin)

    assert resultado.nome == 'admin'
    assert resultado.protegido


def test_garantir_admin_retorna_none_se_admin_existe(
    user_service, user_repository_mock
):
    user_repository_mock.existe_usuario_papel.return_value = True
    papel_admin = Papel(nome='Administrador', protegido=True)

    resultado = user_service.garantir_admin(papel_admin)

    assert resultado is None
