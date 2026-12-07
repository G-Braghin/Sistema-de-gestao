from http import HTTPStatus


def test_cadastrar_usuario_api(client_api, token_admin):
    cadastro = {'nome': 'Bob', 'senha': 'senha'}

    response = client_api.post(
        '/usuarios/cadastro',
        json=cadastro,
        headers={'Authorization': f'Bearer {token_admin}'},
    )
    assert response.status_code == HTTPStatus.CREATED

    dados = response.json()

    assert dados['id'] is not None
    assert dados['nome'] == 'Bob'
    assert dados['papeis'] == []
    assert dados['ativo'] is True


def test_cadastrar_usuario_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.post(
        '/usuarios/cadastro',
        json={'nome': 'Bob', 'senha': 'senha'},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_listar_usuarios_retorna_lista_api(client_api, funcionario, token_admin):

    response = client_api.get(
        '/usuarios/listar', headers={'Authorization': f'Bearer {token_admin}'}
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['usuarios'][1] == {
        'id': funcionario.id,
        'nome': funcionario.nome,
        'ativo': funcionario.ativo,
        'papeis': [
            {'nome': papel.nome, 'descricao': papel.descricao}
            for papel in funcionario.papeis
        ],
    }


def test_funcionario_listar_usuarios_sem_permissao_retorna_403(
    client_api, token_funcionario
):
    response = client_api.get(
        '/usuarios/listar', headers={'Authorization': f'Bearer {token_funcionario}'}
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_atualizar_status_usuario_ativo_para_inativo_api(
    client_api, token_admin, funcionario
):
    response = client_api.patch(
        f'usuarios/{funcionario.id}/atualizar-status',
        json={'ativo': False},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Usuario {funcionario.nome} desativado com sucesso.'
    }


def test_atualizar_status_usuario_inativo_para_ativo_api(
    client_api, token_admin, funcionario_inativo
):
    response = client_api.patch(
        f'usuarios/{funcionario_inativo.id}/atualizar-status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Usuario {funcionario_inativo.nome} ativado com sucesso.'
    }


def test_atualizar_status_retorna_422_se_service_retornar_value_error(
    client_api, mock_usuario_service_api, token_admin
):
    mock_usuario_service_api.atualizar_status.side_effect = ValueError(
        'Usuario ja esta ativo.'
    )
    response = client_api.patch(
        'usuarios/1/atualizar-status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
    assert response.json() == {'detail': 'Usuario ja esta ativo.'}


def test_atualizar_status_retorna_404_se_service_retornar_lookup_eroor(
    client_api, mock_usuario_service_api, token_admin
):
    mock_usuario_service_api.atualizar_status.side_effect = LookupError(
        'Usuario nao encontrado.'
    )
    response = client_api.patch(
        'usuarios/1/atualizar-status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuario nao encontrado.'}


def test_atualizar_status_sem_permissao_retorna_403(client_api, token_funcionario):

    response = client_api.patch(
        'usuarios/1/atualizar-status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_resetar_senha_de_funcionario_api(client_api, funcionario, token_admin):

    response = client_api.patch(
        f'/usuarios/{funcionario.id}/resetar-senha',
        json={'nova_senha': 'nova_senha'},
        headers={'Authorization': f'Bearer {token_admin}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Senha de {funcionario.nome} redefinida com sucesso.'
    }


def test_resetar_senha_retorna_404_se_service_retornar_lookup_error(
    client_api, mock_usuario_service_api, token_admin
):
    mock_usuario_service_api.resetar_senha.side_effect = LookupError(
        'ID nao encontrado.'
    )
    response = client_api.patch(
        '/usuarios/999999/resetar-senha',
        json={'nova_senha': 'nova_senha'},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'ID nao encontrado.'}


def test_resetar_senha_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.patch(
        '/usuarios/1/resetar-senha',
        json={'nova_senha': 'nova_senha'},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}
