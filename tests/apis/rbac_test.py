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
    assert response.json() == {'nome': 'Funcionario', 'descricao': 'Uma descricao'}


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
