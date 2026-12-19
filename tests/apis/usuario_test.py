from http import HTTPStatus

from src.core.exceptions import (
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)


def test_atualizar_propria_senha_api(client_api, funcionario, token_funcionario):
    response = client_api.patch(
        '/usuarios/senha',
        json={'senha_atual': funcionario.senha_limpa, 'nova_senha': 'nova-senha'},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'mensagem': 'Senha atualizada com sucesso.'}


def test_atualizar_senha_retorna_422_se_service_retornar_validation_error(
    client_api, mock_usuario_service_api, token_funcionario
):
    mock_usuario_service_api.atualizar_senha_usuario.side_effect = ValidationError(
        'A nova senha nao pode ser igual a atual.'
    )

    response = client_api.patch(
        '/usuarios/senha',
        json={
            'senha_atual': 'senha-atual',
            'nova_senha': 'nova-atual',
        },
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
    assert response.json() == {'detail': 'A nova senha nao pode ser igual a atual.'}


# Caso ocorra algo no meio do processo e o usuario nao exista mais no banco de dados
def test_atualizar_senha_retorna_404_se_service_retornar_not_found_error(
    client_api, mock_usuario_service_api, token_funcionario
):
    mock_usuario_service_api.atualizar_senha_usuario.side_effect = NotFoundError(
        'Usuario nao encontrado.'
    )
    response = client_api.patch(
        '/usuarios/senha',
        json={
            'senha_atual': 'senha-atual',
            'nova_senha': 'nova_senha',
        },
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuario nao encontrado.'}


def test_atualizar_senha_retorna_403_se_service_retornar_permission_denied_error(
    client_api, mock_usuario_service_api, token_funcionario
):
    mock_usuario_service_api.atualizar_senha_usuario.side_effect = (
        PermissionDeniedError('Usuario inativo.')
    )
    response = client_api.patch(
        '/usuarios/senha',
        json={
            'senha_atual': 'senha-atual',
            'nova_senha': 'nova_senha',
        },
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Usuario inativo.'}
