from http import HTTPStatus

import pytest

from src.core.exceptions import (
    ConflictError,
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


def test_cadastrar_usuario_api(client_api, token_admin, papel_gerente):
    cadastro = {'nome': 'Bob', 'senha': 'senha', 'papeis_ids': [papel_gerente.id]}

    response = client_api.post(
        '/usuarios',
        json=cadastro,
        headers={'Authorization': f'Bearer {token_admin}'},
    )
    assert response.status_code == HTTPStatus.CREATED

    dados = response.json()

    assert dados['id'] is not None
    assert dados['nome'] == 'Bob'
    assert dados['papeis'] == [
        {
            'id': papel_gerente.id,
            'nome': papel_gerente.nome,
        }
    ]


def test_cadastrar_usuario_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.post(
        '/usuarios',
        json={'nome': 'Bob', 'senha': 'senha', 'papeis_ids': []},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_listar_usuarios_retorna_lista_api(client_api, funcionario, token_admin):

    response = client_api.get(
        '/usuarios', headers={'Authorization': f'Bearer {token_admin}'}
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['usuarios'][0] == {
        'id': funcionario.id,
        'nome': funcionario.nome,
        'papeis': [
            {
                'id': papel.id,
                'nome': papel.nome,
            }
            for papel in funcionario.papeis
        ],
    }


def test_funcionario_listar_usuarios_sem_permissao_retorna_403(
    client_api, token_funcionario
):
    response = client_api.get(
        '/usuarios/', headers={'Authorization': f'Bearer {token_funcionario}'}
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_buscar_usuarios_api(client_api, token_admin, funcionario):
    response = client_api.get(
        f'/usuarios/{funcionario.id}',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': funcionario.id,
        'nome': funcionario.nome,
        'ativo': funcionario.ativo,
        'papeis': [
            {
                'id': papel.id,
                'nome': papel.nome,
                'descricao': papel.descricao,
                'nivel': papel.nivel,
            }
            for papel in funcionario.papeis
        ],
    }


def test_atualizar_status_usuario_ativo_para_inativo_api(
    client_api, token_admin, funcionario
):
    response = client_api.patch(
        f'/usuarios/{funcionario.id}/status',
        json={'ativo': False},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Usuário {funcionario.nome} desativado com sucesso.'
    }


def test_atualizar_status_usuario_inativo_para_ativo_api(
    client_api, token_admin, funcionario_inativo
):
    response = client_api.patch(
        f'/usuarios/{funcionario_inativo.id}/status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Usuário {funcionario_inativo.nome} ativado com sucesso.'
    }


def test_atualizar_status_retorna_409_se_service_retornar_conflict_error(
    client_api, mock_usuario_service_api, token_admin
):
    mock_usuario_service_api.atualizar_status.side_effect = ConflictError(
        'Usuario ja esta ativo.'
    )
    response = client_api.patch(
        '/usuarios/1/status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'Usuario ja esta ativo.'}


def test_atualizar_status_retorna_404_se_service_retornar_not_found_error(
    client_api, mock_usuario_service_api, token_admin
):
    mock_usuario_service_api.atualizar_status.side_effect = NotFoundError(
        'Usuario nao encontrado.'
    )
    response = client_api.patch(
        '/usuarios/1/status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuario nao encontrado.'}


def test_atualizar_status_sem_permissao_retorna_403(client_api, token_funcionario):

    response = client_api.patch(
        '/usuarios/1/status',
        json={'ativo': True},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_resetar_senha_de_funcionario_api(client_api, funcionario, token_admin):

    response = client_api.patch(
        f'/usuarios/{funcionario.id}/senha',
        json={'nova_senha': 'nova_senha'},
        headers={'Authorization': f'Bearer {token_admin}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Senha de {funcionario.nome} redefinida com sucesso.'
    }


def test_resetar_senha_retorna_404_se_service_retornar_not_found_error(
    client_api, mock_usuario_service_api, token_admin
):
    mock_usuario_service_api.resetar_senha.side_effect = NotFoundError(
        'ID nao encontrado.'
    )
    response = client_api.patch(
        '/usuarios/999999/senha',
        json={'nova_senha': 'nova_senha'},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'ID nao encontrado.'}


def test_resetar_senha_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.patch(
        '/usuarios/1/senha',
        json={'nova_senha': 'nova_senha'},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_atribuir_papeis_api(client_api, token_admin, funcionario, papel_gerente):
    response = client_api.put(
        f'/usuarios/{funcionario.id}/papeis',
        json={'papeis_ids': [papel_gerente.id]},
        headers={'Authorization': f'Bearer {token_admin}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Papel atribuído a {funcionario.nome} com sucesso.'
    }


@pytest.mark.parametrize(
    ('erro', 'mensagem', 'status'),
    [
        (
            ValidationError,
            'Papeis enviados duplicados.',
            HTTPStatus.UNPROCESSABLE_CONTENT,
        ),
        (NotFoundError, 'Um ou mais papeis nao encontrados.', HTTPStatus.NOT_FOUND),
        (
            PermissionDeniedError,
            'Sem permissao para alterar papeis deste usuario',
            HTTPStatus.FORBIDDEN,
        ),
    ],
)
def test_atribuir_papeis_service_retorna_erro(
    client_api, mock_usuario_service_api, token_admin, erro, mensagem, status
):

    mock_usuario_service_api.atribuir_papel.side_effect = erro(mensagem)
    lista_ids = [1, 1]
    response = client_api.put(
        '/usuarios/2/papeis',
        json={'papeis_ids': lista_ids},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == status


def test_dados_usuario_logado_api(client_api, token_funcionario, funcionario):
    cod_permissoes = sorted({
        perm.codigo for papel in funcionario.papeis for perm in papel.permissoes
    })
    papeis_esperados = [
        {
            'id': papel.id,
            'nome': papel.nome,
            'descricao': papel.descricao,
            'nivel': papel.nivel,
        }
        for papel in funcionario.papeis
    ]

    response = client_api.get(
        '/usuarios/me',
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': funcionario.id,
        'nome': funcionario.nome,
        'papeis': papeis_esperados,
        'permissoes': cod_permissoes,
    }
