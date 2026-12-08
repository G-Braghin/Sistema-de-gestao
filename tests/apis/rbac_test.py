from http import HTTPStatus


def test_criar_papel_api(client_api, token_admin):
    response = client_api.post(
        '/rbac/criar/papel',
        json={
            'nome': 'funcionario   ',
            'descricao': 'Uma descricao',
            'codigos_permissoes': [],
        },
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['id'] is not None
    assert response.json()['nome'] == 'Funcionario'
    assert response.json()['descricao'] == 'Uma descricao'


def test_criar_papel_retorna_422_se_service_retorna_value_error(
    client_api, mock_rbac_service_api, token_admin
):
    mock_rbac_service_api.criar_papel.side_effect = ValueError('Papel ja existe')

    response = client_api.post(
        '/rbac/criar/papel',
        json={
            'nome': 'funcionario',
            'descricao': 'Uma descricao',
            'codigos_permissoes': [],
        },
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
    assert response.json() == {'detail': 'Papel ja existe'}


def test_listar_papeis_api(client_api, token_admin, papel_admin):
    response = client_api.get(
        '/rbac/papel/listar',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    for papel in response.json():
        assert papel['id'] == papel_admin.id
        assert papel['nome'] == papel_admin.nome
        assert papel['descricao'] == papel_admin.descricao


def test_buscar_papel_detalhes_api(client_api, token_admin, papel_admin):
    response = client_api.get(
        f'/rbac/papel/buscar/{papel_admin.id}',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['id'] == papel_admin.id
    assert response.json()['nome'] == papel_admin.nome
    assert response.json()['permissoes'] == [
        {
            'id': perm.id,
            'codigo': perm.codigo,
            'descricao': perm.descricao,
        }
        for perm in papel_admin.permissoes
    ]


def test_buscar_papel_detalhes_retorna_404_se_service_retornar_lookuperror(
    client_api, mock_rbac_service_api, token_admin
):
    mock_rbac_service_api.buscar_papel_detalhes.side_effect = LookupError(
        'Papel nao encontrado.'
    )
    response = client_api.get(
        '/rbac/papel/buscar/9',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Papel nao encontrado.'}
