from datetime import timezone
from http import HTTPStatus
from zoneinfo import ZoneInfo

from src.enums import MotivoMovimentacao, TipoMovimentacao


def test_entrada_estoque_api(client_api, token_admin, produto_db, admin):
    response = client_api.post(
        f'/estoque/produtos/{produto_db.id}/entradas',
        json={'quantidade': 10, 'motivo': MotivoMovimentacao.REPOSICAO},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['id'] is not None
    assert response.json()['tipo_movimentacao'] == TipoMovimentacao.ENTRADA
    assert response.json()['motivo'] == MotivoMovimentacao.REPOSICAO
    assert response.json()['id_produto'] == produto_db.id
    assert response.json()['id_usuario'] == admin.id


def test_saida_estoque_api(client_api, token_admin, produto_db, admin):
    response = client_api.post(
        f'/estoque/produtos/{produto_db.id}/saidas',
        json={'quantidade': 2, 'motivo': MotivoMovimentacao.AJUSTE},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['id'] is not None
    assert response.json()['tipo_movimentacao'] == TipoMovimentacao.SAIDA
    assert response.json()['motivo'] == MotivoMovimentacao.AJUSTE
    assert response.json()['id_produto'] == produto_db.id
    assert response.json()['id_usuario'] == admin.id


def test_listar_movimentacao_api(client_api, token_admin, movimentacao):
    data_formatada = (
        movimentacao.created_at
        .replace(tzinfo=timezone.utc)
        .astimezone(ZoneInfo('America/Sao_Paulo'))
        .strftime('%d/%m/%Y %H:%M')
    )

    response = client_api.get(
        '/estoque/movimentacoes',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['movimentacoes'] == [
        {
            'id': movimentacao.id,
            'id_produto': movimentacao.id_produto,
            'id_usuario': movimentacao.id_usuario,
            'quantidade': movimentacao.quantidade,
            'tipo_movimentacao': movimentacao.tipo_movimentacao.value,
            'motivo': movimentacao.motivo.value,
            'created_at': data_formatada,
            'id_venda': None,
        }
    ]


def test_entrada_estoque_retorna_404_se_service_retornar_lookup_error(
    client_api, token_admin
):
    response = client_api.post(
        '/estoque/produtos/999/entradas',
        json={'quantidade': 10, 'motivo': MotivoMovimentacao.REPOSICAO},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Produto nao encontrado!'}


def test_entrada_estoque_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.post(
        '/estoque/produtos/10/entradas',
        json={'quantidade': 10, 'motivo': MotivoMovimentacao.REPOSICAO},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_entrada_saida_retornar_422_se_service_retornar_business_rule_error(
    client_api, token_admin, produto_db
):
    response = client_api.post(
        f'/estoque/produtos/{produto_db.id}/saidas',
        json={'quantidade': 100, 'motivo': MotivoMovimentacao.AJUSTE},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
    assert response.json() == {
        'detail': f'Estoque indisponivel! Disponivel {produto_db.quantidade}.'
    }


def test_entrada_saida_retornar_404_se_service_retornar_lookup_error(
    client_api, token_admin
):
    response = client_api.post(
        '/estoque/produtos/999/saidas',
        json={'quantidade': 10, 'motivo': MotivoMovimentacao.AJUSTE},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Produto nao encontrado!'}


def test_entrada_saida_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.post(
        '/estoque/produtos/10/saidas',
        json={'quantidade': 10, 'motivo': MotivoMovimentacao.AJUSTE},
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_listar_movimentacao_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.get(
        '/estoque/movimentacoes',
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}
