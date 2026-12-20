from datetime import timezone
from http import HTTPStatus
from zoneinfo import ZoneInfo

from src.core.exceptions import BusinessRuleError, NotFoundError
from src.enums import StatusVenda


def test_realizar_venda_api(client_api, token_admin, cliente_db, produto_db, admin):
    itens = [{'id_produto': produto_db.id, 'quantidade': 1}]

    response = client_api.post(
        '/vendas',
        json={'id_cliente': cliente_db.id, 'itens': itens},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['id'] is not None
    assert response.json()['id_cliente'] == cliente_db.id
    assert response.json()['id_usuario'] == admin.id
    assert response.json()['status'] == StatusVenda.CONCLUIDA
    for item in response.json()['itens']:
        assert item['id'] is not None
        assert item['id_produto'] == produto_db.id
        assert item['quantidade'] == 1


def test_cancelar_venda_api(client_api, token_admin, venda):

    response = client_api.post(
        f'/vendas/{venda.id}/cancelamento',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['status'] == StatusVenda.CANCELADA


def test_listar_resumo_venda_api(
    client_api, token_admin, venda, cliente_db, usuario_db
):
    hora_formatada = (
        venda.created_at
        .replace(tzinfo=timezone.utc)
        .astimezone(ZoneInfo('America/Sao_Paulo'))
        .strftime('%d/%m/%Y %H:%M')
    )
    valor_formatado = (
        f'R$ {venda.valor_total:,.2f}'
        .replace(',', 'X')
        .replace('.', ',')
        .replace('X', '.')
    )
    response = client_api.get(
        '/vendas',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['vendas'] == [
        {
            'id_venda': venda.id,
            'nome_cliente': cliente_db.nome,
            'nome_vendedor': usuario_db.nome,
            'data_venda': hora_formatada,
            'valor_total': valor_formatado,
            'status': StatusVenda.CONCLUIDA.value,
        }
    ]


def test_listar_venda_detalhe_api(client_api, token_admin, venda):
    response = client_api.get(
        f'/vendas/{venda.id}',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json()['id'] == venda.id
    assert response.json()['id_cliente'] == venda.id_cliente
    assert response.json()['id_usuario'] == venda.id_usuario
    assert response.json()['status'] == venda.status
    for item in response.json()['itens']:
        for venda_item in venda.itens:
            assert item['id'] == venda_item.id
            assert item['id_produto'] == venda_item.id_produto
            assert item['quantidade'] == venda_item.quantidade


def test_realizar_venda_retorna_422_se_service_retornar_business_rule_error(
    client_api, token_admin, mock_venda_service_api
):
    itens = [{'id_produto': 1, 'quantidade': 1}]
    mock_venda_service_api.realizar_venda.side_effect = BusinessRuleError(
        'Cliente desativado.'
    )

    response = client_api.post(
        '/vendas',
        json={'id_cliente': 10, 'itens': itens},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT
    assert response.json() == {'detail': 'Cliente desativado.'}


def test_realizar_venda_retorna_404_se_service_retornar_not_found_error(
    client_api, token_admin, mock_venda_service_api
):
    itens = [{'id_produto': 1, 'quantidade': 1}]
    mock_venda_service_api.realizar_venda.side_effect = NotFoundError(
        'Cliente nao encontrado.'
    )

    response = client_api.post(
        '/vendas',
        json={'id_cliente': 999, 'itens': itens},
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Cliente nao encontrado.'}


def test_cancelar_venda_retorna_404_se_service_retornar_not_found_error(
    client_api, token_admin, mock_venda_service_api
):
    mock_venda_service_api.cancelar_venda.side_effect = NotFoundError(
        'Venda nao encontrado.'
    )

    response = client_api.post(
        '/vendas/999/cancelamento',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Venda nao encontrado.'}


def test_cancelar_venda_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.post(
        '/vendas/999/cancelamento',
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_listar_venda_resumo_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.get(
        '/vendas',
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}


def test_listar_venda_detalhe_retorna_404_se_service_retornar_not_found_error(
    client_api, token_admin, mock_venda_service_api
):
    mock_venda_service_api.listar_venda_itens.side_effect = NotFoundError(
        'Venda nao encontrada.'
    )

    response = client_api.get(
        '/vendas/999',
        headers={'Authorization': f'Bearer {token_admin}'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Venda nao encontrada.'}


def test_listar_venda_detalhe_sem_permissao_retorna_403(client_api, token_funcionario):
    response = client_api.get(
        '/vendas/10',
        headers={'Authorization': f'Bearer {token_funcionario}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Operacao nao permitida.'}
