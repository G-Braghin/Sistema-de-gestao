from http import HTTPStatus

import pytest

from src.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)


def test_criar_papel_api(client_api, token_admin):
    response = client_api.post(
        '/rbac/papeis',
        json={
            'nome': 'funcionario   ',
            'descricao': 'Uma descricao',
            'permissoes_ids': [],
            'nivel': 10,
        },
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['id'] is not None
    assert response.json()['nome'] == 'Funcionario'
    assert response.json()['descricao'] == 'Uma descricao'
    assert response.json()['nivel'] == 10


@pytest.mark.parametrize(
    ('erro', 'mensagem', 'status'),
    [
        (ConflictError, 'Papel ja existe.', HTTPStatus.CONFLICT),
        (PermissionDeniedError, 'Sem permissao...', HTTPStatus.FORBIDDEN),
    ],
)
def test_criar_papel_retorna_erro_customizado(
    client_api, mock_rbac_service_api, token_admin, erro, mensagem, status
):
    mock_rbac_service_api.criar_papel.side_effect = erro(mensagem)

    response = client_api.post(
        '/rbac/papeis',
        json={
            'nome': 'funcionario',
            'descricao': 'Uma descricao',
            'permissoes_ids': [],
            'nivel': 10,
        },
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == status
    assert response.json() == {'detail': mensagem}


def test_listar_papeis_api(client_api, token_admin, papel_admin):
    response = client_api.get(
        '/rbac/papeis/',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    for papel in response.json()['papeis']:
        assert papel['id'] == papel_admin.id
        assert papel['nome'] == papel_admin.nome
        assert papel['descricao'] == papel_admin.descricao
        assert papel['nivel'] == papel_admin.nivel


def test_buscar_papel_detalhes_api(client_api, token_admin, papel_gerente):
    response = client_api.get(
        f'/rbac/papeis/{papel_gerente.id}',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['id'] == papel_gerente.id
    assert response.json()['nome'] == papel_gerente.nome
    assert response.json()['nivel'] == papel_gerente.nivel
    assert response.json()['permissoes'] == [
        {
            'id': perm.id,
            'codigo': perm.codigo,
            'descricao': perm.descricao,
        }
        for perm in papel_gerente.permissoes
    ]


@pytest.mark.parametrize(
    ('erro', 'mensagem', 'status'),
    [
        (NotFoundError, 'Papel nao encontrado.', HTTPStatus.NOT_FOUND),
        (PermissionDeniedError, 'Sem permissao...', HTTPStatus.FORBIDDEN),
    ],
)
def test_buscar_papel_detalhes_service_retorna_erro(
    client_api, mock_rbac_service_api, token_admin, erro, mensagem, status
):
    mock_rbac_service_api.buscar_papel_detalhes.side_effect = erro(mensagem)
    response = client_api.get(
        '/rbac/papeis/9',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == status
    assert response.json() == {'detail': mensagem}


def test_deletar_papel_api(client_api, token_admin, papel_gerente):
    response = client_api.delete(
        f'/rbac/papeis/{papel_gerente.id}',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'mensagem': 'Papel deletado com sucesso!'}


@pytest.mark.parametrize(
    ('erro', 'mensagem', 'status'),
    [
        (NotFoundError, 'Papel nao encontrado', HTTPStatus.NOT_FOUND),
        (
            BusinessRuleError,
            'Papel protegido pelo sistema',
            HTTPStatus.UNPROCESSABLE_CONTENT,
        ),
    ],
)
def test_deletar_papel_service_retornar_erro(
    client_api, token_admin, mock_rbac_service_api, erro, mensagem, status
):
    mock_rbac_service_api.deletar_papel.side_effect = erro(mensagem)
    response = client_api.delete(
        '/rbac/papeis/1',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == status
    assert response.json() == {'detail': mensagem}


def test_editar_permissoes_api(client_api, token_admin, papel_gerente):
    response = client_api.put(
        f'/rbac/papeis/{papel_gerente.id}/permissoes',
        json={'permissoes_ids': []},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'mensagem': f'Permissões de {papel_gerente.nome} alterada com sucesso.'
    }


@pytest.mark.parametrize(
    ('erro', 'mensagem', 'status'),
    [
        (ValidationError, 'Permissoes duplicadas', HTTPStatus.UNPROCESSABLE_CONTENT),
        (NotFoundError, 'Papel nao encontrado', HTTPStatus.NOT_FOUND),
        (PermissionDeniedError, 'Papel protegido pelo sistema', HTTPStatus.FORBIDDEN),
    ],
)
def test_editar_permissoes_service_retornar_erro(
    client_api, token_admin, mock_rbac_service_api, erro, mensagem, status
):
    mock_rbac_service_api.editar_permissoes.side_effect = erro(mensagem)

    response = client_api.put(
        '/rbac/papeis/9/permissoes',
        json={'permissoes_ids': []},
        headers={'Authorization': f'Bearer {token_admin}'},
    )
    assert response.status_code == status
    assert response.json() == {'detail': mensagem}


def test_editar_info_papel_api(client_api, token_admin, papel_gerente):
    response = client_api.patch(
        f'/rbac/papeis/{papel_gerente.id}',
        json={'nome': 'novo nome', 'descricao': 'nova descricao', 'nivel': 20},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'id': papel_gerente.id,
        'nome': 'Novo Nome',
        'descricao': 'nova descricao',
        'nivel': 20,
    }


@pytest.mark.parametrize(
    ('erro', 'mensagem', 'status'),
    [
        (
            BusinessRuleError,
            'Informe ao menos um campo para editar',
            HTTPStatus.UNPROCESSABLE_CONTENT,
        ),
        (NotFoundError, 'Papel nao encontrado', HTTPStatus.NOT_FOUND),
        (
            BusinessRuleError,
            'Papel protegido pelo sistema',
            HTTPStatus.UNPROCESSABLE_CONTENT,
        ),
    ],
)
def test_editar_info_papel_service_retorna_erro(
    client_api, token_admin, mock_rbac_service_api, erro, mensagem, status
):
    mock_rbac_service_api.editar_info_papel.side_effect = erro(mensagem)

    response = client_api.patch(
        '/rbac/papeis/9',
        json={'nome': None, 'descricao': None},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == status
    assert response.json() == {'detail': mensagem}


def test_listar_permissoes_api(client_api, token_admin, permissoes):
    response = client_api.get(
        '/rbac/permissoes', headers={'Authorization': f'Bearer {token_admin}'}
    )

    assert response.status_code == HTTPStatus.OK

    dados = response.json()['permissoes']
    permissoes_ordenadas = sorted(permissoes, key=lambda perm: perm.codigo)

    assert len(dados) == len(permissoes_ordenadas)
    assert dados[0]['codigo'] == permissoes_ordenadas[0].codigo
    assert [item['codigo'] for item in dados] == [
        perm.codigo for perm in permissoes_ordenadas
    ]
