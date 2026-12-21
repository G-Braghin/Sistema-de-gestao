import pytest

from src.core.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from src.models import Papel


def test_cadastrar_usuario_service(
    user_service,
    user_repository_mock,
    user_auth_mock,
    mock_rbac_repo,
    mock_hierarquia,
    user_funcionario,
    user_gerente,
    papel_funcionario,
):
    ids = [papel_funcionario.id]
    nome = user_funcionario.nome
    user_funcionario.senha = 'senha-hash'
    user_auth_mock.gerar_senha_hash.return_value = 'senha-hash'
    user_repository_mock.criar.return_value = user_funcionario
    mock_rbac_repo.buscar_papeis_ids.return_value = [papel_funcionario]

    resultado = user_service.cadastrar_usuario(user_gerente, nome, 'senha-hash', ids)

    assert resultado.id == user_funcionario.id
    assert resultado.nome == user_funcionario.nome
    assert resultado.senha == 'senha-hash'
    assert resultado.papeis == [papel_funcionario]
    user_repository_mock.criar.assert_called_once()
    mock_hierarquia.verificar_atribuicao_papeis.assert_called_once_with(
        user_gerente, [papel_funcionario]
    )


def test_resetar_senha_de_funcionario(
    user_service,
    user_auth_mock,
    user_repository_mock,
    mock_hierarquia,
    user_gerente,
    user_funcionario,
):
    user_repository_mock.buscar_por_id_detalhes.return_value = user_funcionario
    user_repository_mock.atualizar.return_value = user_funcionario
    hash_fake = 'novo-hash-criptografado-fake'
    user_auth_mock.gerar_senha_hash.return_value = hash_fake

    resultado = user_service.resetar_senha(
        user_gerente, user_funcionario.id, 'nova-senha'
    )

    assert resultado.id == user_funcionario.id
    assert user_funcionario.senha == hash_fake
    user_auth_mock.gerar_senha_hash.assert_called_once_with('nova-senha')
    user_repository_mock.atualizar.assert_called_once_with(user_funcionario)
    mock_hierarquia.verificar_hierarquia_usuario.assert_called_once_with(
        usuario_logado=user_gerente, usuario_alvo=user_funcionario
    )


@pytest.mark.parametrize(
    ('status_inicial', 'status_final'),
    [(True, False), (False, True)],
)
def test_atualizar_status_usuario(
    user_service,
    user_repository_mock,
    mock_hierarquia,
    user_gerente,
    usuario,
    status_inicial,
    status_final,
):
    usuario.ativo = status_inicial
    user_repository_mock.buscar_por_id_detalhes.return_value = usuario
    user_repository_mock.atualizar.return_value = usuario

    resultado = user_service.atualizar_status(user_gerente, usuario.id, status_final)

    assert resultado is usuario
    assert resultado.ativo is status_final
    user_repository_mock.atualizar.assert_called_once_with(usuario)
    mock_hierarquia.verificar_hierarquia_usuario.assert_called_once_with(
        usuario_logado=user_gerente, usuario_alvo=usuario
    )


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
    user_gerente,
    status_inicial,
    status_solicitado,
    mensagem,
):
    usuario.ativo = status_solicitado

    user_repository_mock.buscar_por_id_detalhes.return_value = usuario

    with pytest.raises(ConflictError, match=mensagem):
        user_service.atualizar_status(user_gerente, usuario.id, status_solicitado)

    assert usuario.ativo is status_inicial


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

    with pytest.raises(AuthenticationError, match='Senha atual incorreta'):
        user_service.atualizar_senha_usuario(usuario, 'senha-incorreta', 'senha-nova')


def test_atualizar_senha_rejeita_nova_senha_igual_a_atual(user_service, usuario):
    senha_hash_original = usuario.senha

    with pytest.raises(
        ValidationError, match='A nova senha nao pode ser igual a atual'
    ):
        user_service.atualizar_senha_usuario(usuario, 'senha-atual', 'senha-atual')
    assert usuario.senha == senha_hash_original


def test_listar_usuarios_service(
    user_service, user_repository_mock, mock_hierarquia, user_gerente, usuario
):
    usuarios = [usuario, user_gerente]
    user_repository_mock.listar.return_value = usuarios
    mock_hierarquia.filtrar_usuarios_visiveis.return_value = [usuario]

    resultado = user_service.listar_usuarios(user_gerente)

    assert resultado == [usuario]
    user_repository_mock.listar.assert_called_once()
    mock_hierarquia.filtrar_usuarios_visiveis.assert_called_once_with(
        user_gerente, usuarios
    )


def test_garantir_admin_se_admin_nao_existe(
    user_service, user_repository_mock, user_auth_mock, monkeypatch
):
    monkeypatch.setenv('SENHA_ADMIN', 'senha_secreta')
    monkeypatch.setenv('NOME_ADMIN', 'Admin')

    user_repository_mock.existe_usuario_papel.return_value = False
    user_auth_mock.gerar_senha_hash.return_value = 'senha-hash'
    user_repository_mock.criar.side_effect = lambda u: u

    papel_admin = Papel(nome='Administrador', protegido=True)

    resultado = user_service.garantir_admin(papel_admin)

    user_repository_mock.existe_usuario_papel.assert_called_once_with('Administrador')
    user_auth_mock.gerar_senha_hash.assert_called_once_with('senha_secreta')
    user_repository_mock.criar.assert_called_once()

    assert resultado.nome == 'Admin'
    assert resultado.senha == 'senha-hash'
    assert resultado.papeis == [papel_admin]
    assert resultado.protegido is True


def test_garantir_admin_retorna_none_se_admin_existe(
    user_service, user_repository_mock
):
    user_repository_mock.existe_usuario_papel.return_value = True
    papel_admin = Papel(nome='Administrador', protegido=True)

    resultado = user_service.garantir_admin(papel_admin)

    assert resultado is None


def test_atribuir_papel(
    user_service,
    user_repository_mock,
    mock_rbac_repo,
    mock_hierarquia,
    user_gerente,
    usuario,
    papel_funcionario,
):
    usuario.papeis = []
    user_repository_mock.buscar_por_id_detalhes.return_value = usuario
    mock_rbac_repo.buscar_papeis_ids.return_value = [papel_funcionario]

    user_repository_mock.atualizar.return_value = usuario

    resultado = user_service.atribuir_papel(
        user_gerente, usuario.id, [papel_funcionario.id]
    )

    assert resultado.papeis == [papel_funcionario]
    assert resultado.id == usuario.id
    mock_hierarquia.verificar_hierarquia_usuario.assert_called_once_with(
        user_gerente, usuario
    )
    mock_hierarquia.verificar_atribuicao_papeis.assert_called_once_with(
        user_gerente, [papel_funcionario]
    )


def test_buscar_propria_conta_detalhe(
    user_service, user_repository_mock, mock_hierarquia, user_funcionario
):
    id_alvo = user_funcionario.id
    user_repository_mock.buscar_por_id_detalhes.return_value = user_funcionario

    resultado = user_service.buscar_usuario_detalhes(user_funcionario, id_alvo)

    assert resultado == user_funcionario
    assert resultado.id == id_alvo

    user_repository_mock.buscar_por_id_detalhes.assert_called_once_with(id_alvo)
    mock_hierarquia.verificar_hierarquia_usuario.assert_not_called()


def test_buscar_outro_usuario_detalhes(
    user_service, user_repository_mock, mock_hierarquia, user_funcionario, user_gerente
):
    id_alvo = user_funcionario.id
    user_repository_mock.buscar_por_id_detalhes.return_value = user_funcionario

    resultado = user_service.buscar_usuario_detalhes(user_gerente, id_alvo)

    assert resultado == user_funcionario
    assert resultado.id == id_alvo

    user_repository_mock.buscar_por_id_detalhes.assert_called_once_with(id_alvo)
    mock_hierarquia.verificar_hierarquia_usuario.assert_called_once()


def test_obter_usuario_nao_encontrado(user_service, user_repository_mock):
    usuario_id = 999
    user_repository_mock.buscar_por_id_detalhes.return_value = None
    with pytest.raises(NotFoundError, match='Usuário não encontrado.'):
        user_service._obter_usuario(usuario_id)


def test_verificar_nao_pode_modificar_usuario_protegido(
    user_service, user_gerente, usuario
):
    usuario.protegido = True
    with pytest.raises(BusinessRuleError, match='Usuario protegido pelo sistema.'):
        user_service._verificar_pode_modificar(usuario, user_gerente)


def test_verificar_usuario_nao_pode_alterar_propria_conta(user_service, usuario):
    usuario.id = 9
    usuario_alvo = usuario
    with pytest.raises(
        BusinessRuleError, match='Nao e possivel modificar a propria conta.'
    ):
        user_service._verificar_pode_modificar(usuario_alvo, usuario)


def test_buscar_papeis_duplicatos(user_service, papel_funcionario, papel_gerente):
    papeis_ids = [papel_funcionario.id, papel_funcionario.id, papel_gerente.id]
    with pytest.raises(ValidationError, match='Existem papeis duplicados.'):
        user_service._buscar_papeis(papeis_ids)


def test_buscar_papeis_nao_encontrados(user_service, mock_rbac_repo):
    papeis_ids = [9]
    mock_rbac_repo.buscar_papeis_ids.return_value = []
    with pytest.raises(
        NotFoundError, match='Um ou mais papeis informados nao foram encontrados.'
    ):
        user_service._buscar_papeis(papeis_ids)
