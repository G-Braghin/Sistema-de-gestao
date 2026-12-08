import re

import pytest

from src.models import Papel


def test_sincronizar_permissoes_adicinar(rbac_service, mock_rbac_repo, permissoes):

    mock_rbac_repo.listar_permissoes.return_value = []
    adicionados = len(permissoes)

    resultado = rbac_service.sincronizar_permissoes()

    assert resultado['adicionadas'] == adicionados
    assert resultado['atualizadas'] == 0
    assert resultado['removidas'] == 0


def test_sincronizar_permissoes_atualizar(rbac_service, mock_rbac_repo, permissoes):
    mock_rbac_repo.listar_permissoes.return_value = permissoes
    permissoes[0].descricao = 'Nova descricao'

    resultado = rbac_service.sincronizar_permissoes()

    assert resultado['adicionadas'] == 0
    assert resultado['atualizadas'] == 1
    assert resultado['removidas'] == 0


def test_sincronizar_permissoes_deletar_obsoletos(
    rbac_service, mock_rbac_repo, permissoes
):
    permissoes_banco = permissoes
    permissoes[0].codigo = 'usuario:deletar'

    mock_rbac_repo.listar_permissoes.return_value = permissoes_banco

    resultado = rbac_service.sincronizar_permissoes()

    assert resultado['adicionadas'] == 1
    assert resultado['atualizadas'] == 0
    assert resultado['removidas'] == 1


def test_criar_papel(rbac_service, mock_rbac_repo, papel):

    mock_rbac_repo.buscar_papel_nome.return_value = None
    mock_rbac_repo.criar_papel.return_value = papel

    resultado = rbac_service.criar_papel(
        papel.nome, papel.descricao, codigos_permissoes=[]
    )

    assert resultado == papel


def test_criar_papel_ja_existente(rbac_service, mock_rbac_repo, papel):

    mock_rbac_repo.buscar_papel_nome.return_value = papel

    with pytest.raises(ValueError, match='Ja existe um papel com este nome.'):
        rbac_service.criar_papel(papel.nome, papel.descricao, [])


def test_criar_papel_com_permissao_inexistente(
    rbac_service, mock_rbac_repo, papel, permissoes
):
    codi_inavalido = ['venda:deletar']

    mock_rbac_repo.buscar_papel_nome.return_value = None
    mock_rbac_repo.buscar_permissoes_codigos.return_value = permissoes

    with pytest.raises(
        ValueError, match=re.escape(f'Permissoes inexistentes: {codi_inavalido}')
    ):
        rbac_service.criar_papel(papel.nome, papel.descricao, codi_inavalido)


def test_garantir_papel_admin_se_nao_existe(rbac_service, mock_rbac_repo, permissoes):

    mock_rbac_repo.buscar_papel_nome.return_value = None
    mock_rbac_repo.listar_permissoes.return_value = permissoes

    resultado = rbac_service.garantir_papel_admin()

    mock_rbac_repo.buscar_papel_nome.assert_called_once_with('Administrador')
    mock_rbac_repo.criar_papel.assert_called_once()

    mock_rbac_repo.criar_papel.side_effect = lambda papel: papel
    papel_criado = mock_rbac_repo.criar_papel.call_args[0][0]

    assert isinstance(papel_criado, Papel)
    assert papel_criado.nome == 'Administrador'
    assert papel_criado.descricao == 'Tem permissao total ao rescursos do sistema.'
    assert papel_criado.protegido is True

    mock_rbac_repo.listar_permissoes.assert_called_once()
    assert resultado == papel_criado
    assert resultado.permissoes == permissoes


def test_garantir_papel_admin_se_ja_existe(rbac_service, mock_rbac_repo, permissoes):

    papel_existente = Papel(
        nome='Administrador',
        descricao='Tem permissao total ao rescursos do sistema.',
        protegido=True,
    )

    mock_rbac_repo.buscar_papel_nome.return_value = papel_existente
    mock_rbac_repo.listar_permissoes.return_value = permissoes

    resultado = rbac_service.garantir_papel_admin()

    mock_rbac_repo.buscar_papel_nome.assert_called_once_with('Administrador')
    mock_rbac_repo.criar_papel.assert_not_called()

    mock_rbac_repo.listar_permissoes.assert_called_once()
    assert resultado == papel_existente
    assert resultado.permissoes == permissoes


def test_listar_papeis(rbac_service, mock_rbac_repo, papel):
    mock_rbac_repo.listar_papeis.return_value = [papel]

    resultado = rbac_service.listar_papeis()

    assert resultado == [papel]
    assert resultado[0].id == papel.id
    assert resultado[0].nome == papel.nome
    assert resultado[0].descricao == papel.descricao


def test_buscar_papel_destalhes(rbac_service, mock_rbac_repo, papel, permissoes):
    papel.permissoes = permissoes

    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel

    resultado = rbac_service.buscar_papel_detalhes(papel.id)

    assert resultado == papel
    assert resultado.id == papel.id
    assert resultado.permissoes == permissoes


def test_buscar_papel_detalhes_retorna_none(rbac_service, mock_rbac_repo):
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = None

    with pytest.raises(LookupError, match='Papel nao encontrado no banco.'):
        rbac_service.buscar_papel_detalhes(9)
