import pytest

from src.models import Papel


def test_cadastrar_usuario_service(
    user_service,
    user_repository_mock,
    user_auth_mock,
    mock_rbac_repo,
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


def test_resetar_senha_de_funcionario(
    user_service,
    user_auth_mock,
    user_repository_mock,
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


@pytest.mark.parametrize(
    ('status_inicial', 'status_final'),
    [(True, False), (False, True)],
)
def test_atualizar_status_usuario(
    user_service,
    user_repository_mock,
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

    with pytest.raises(ValueError, match=mensagem):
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

    with pytest.raises(ValueError, match='Senha atual incorreta'):
        user_service.atualizar_senha_usuario(usuario, 'senha-incorreta', 'senha-nova')


def test_atualizar_senha_rejeita_usuario_inexistente(
    user_service, user_repository_mock, usuario
):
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


def test_atribuir_papel(
    user_service,
    user_repository_mock,
    mock_rbac_repo,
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


def test_verificar_usuario_nao_encontrado(user_service):
    usuario_alvo = None
    with pytest.raises(LookupError, match='Usuário não encontrado.'):
        user_service._verificar_usuario(usuario_alvo)


def test_verificar_usuario_protegido(user_service, usuario):
    usuario.protegido = True
    with pytest.raises(PermissionError, match='Usuario protegido pelo sistema.'):
        user_service._verificar_usuario(usuario)


def test_verificar_usuario_tenta_alterar_propria_conta(user_service, usuario):
    usuario.id = 9
    with pytest.raises(ValueError, match='Nao e possivel modificar a propria conta.'):
        user_service._verificar_usuario(usuario_alvo=usuario, usuario_logado=usuario)


def test_buscar_e_validar_papeis_duplicatos(
    user_service, papel_funcionario, papel_gerente, usuario
):
    papeis_ids = [papel_funcionario.id, papel_funcionario.id, papel_gerente.id]
    with pytest.raises(ValueError, match='Existem papeis duplicados.'):
        user_service._buscar_e_validar_papeis(papeis_ids, usuario, None)


def test_buscar_e_validar_papeis_nao_encontrados(user_service, usuario, mock_rbac_repo):
    papeis_ids = [9]
    mock_rbac_repo.buscar_papeis_ids.return_value = []
    with pytest.raises(
        LookupError, match='Um ou mais papeis informados nao foram encontrados.'
    ):
        user_service._buscar_e_validar_papeis(papeis_ids, usuario, None)


def test_verificar_papeis_usuario_logado_sem_papel(
    user_service, usuario, papel_funcionario
):
    usuario_logado = usuario
    papeis = [papel_funcionario]
    usuario_alvo = None
    with pytest.raises(
        PermissionError, match='Usuario logado nao possui papeis atribuidos.'
    ):
        user_service._verificar_papeis(usuario_logado, papeis, usuario_alvo)


def test_verificar_papeis_usuario_logado_nivel_menor_que_alvo(
    user_service, user_gerente, user_funcionario, papel_funcionario
):
    usuario_logado = user_funcionario
    papeis = [papel_funcionario]
    usuario_alvo = user_gerente
    with pytest.raises(
        PermissionError, match='Sem permissao para alterar papeis deste usuario'
    ):
        user_service._verificar_papeis(usuario_logado, papeis, usuario_alvo)


def test_verificar_papeis_atribuir_papel_maior_que_o_proprio(
    user_service, user_gerente, papel_gerente
):
    usuario_logado = user_gerente
    papeis = [papel_gerente]
    usuario_alvo = None
    with pytest.raises(
        PermissionError,
        match='Voce nao pode atribuir um papel de nivel igual ou superior ao seu.',
    ):
        user_service._verificar_papeis(usuario_logado, papeis, usuario_alvo)
