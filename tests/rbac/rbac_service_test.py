import pytest

from src.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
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


def test_criar_papel(
    rbac_service, mock_rbac_repo, mock_hierarquia, papel, user_gerente
):

    mock_rbac_repo.buscar_papel_nome.return_value = None
    mock_rbac_repo.buscar_permissoes_id.return_value = []
    mock_rbac_repo.criar_papel.return_value = papel

    resultado = rbac_service.criar_papel(
        user_gerente, papel.nome, papel.descricao, nivel=10, permissoes_ids=[]
    )

    assert resultado == papel
    mock_hierarquia.verificar_criacao_papel.assert_called_once_with(user_gerente, 10)
    mock_hierarquia.verificar_permissoes_delegaveis.assert_called_once_with(
        user_gerente, []
    )


def test_criar_papel_ja_existente(rbac_service, mock_rbac_repo, papel, user_gerente):

    mock_rbac_repo.buscar_papel_nome.return_value = papel

    with pytest.raises(ConflictError, match='Ja existe um papel com este nome.'):
        rbac_service.criar_papel(
            user_gerente, papel.nome, papel.descricao, nivel=10, permissoes_ids=[]
        )


def test_criar_papel_com_permissao_inexistente(
    rbac_service, mock_rbac_repo, papel, user_gerente
):
    permissoes_ids = [99]

    mock_rbac_repo.buscar_papel_nome.return_value = None
    mock_rbac_repo.buscar_permissoes_id.return_value = []

    with pytest.raises(
        NotFoundError, match='Uma ou mais permissões nao foram encontradas.'
    ):
        rbac_service.criar_papel(
            user_gerente,
            papel.nome,
            papel.descricao,
            nivel=10,
            permissoes_ids=permissoes_ids,
        )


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
    assert papel_criado.descricao == 'Tem permissão total aos recursos do sistema.'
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


def test_listar_papeis(
    rbac_service, mock_rbac_repo, mock_hierarquia, user_gerente, papel_gerente, papel
):
    papeis = [papel, papel_gerente]
    mock_rbac_repo.listar_papeis.return_value = papeis
    mock_hierarquia.filtrar_papeis_visiveis.return_value = [papel]

    resultado = rbac_service.listar_papeis(user_gerente)

    assert resultado == [papel]
    assert resultado[0].id == papel.id
    assert resultado[0].nome == papel.nome
    assert resultado[0].descricao == papel.descricao

    mock_rbac_repo.listar_papeis.assert_called_once()
    mock_hierarquia.filtrar_papeis_visiveis.assert_called_once_with(
        user_gerente, papeis
    )


def test_buscar_papel_destalhes(
    rbac_service, mock_rbac_repo, mock_hierarquia, user_gerente, papel, permissoes
):
    papel.permissoes = permissoes

    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel

    resultado = rbac_service.buscar_papel_detalhes(user_gerente, papel.id)

    assert resultado == papel
    assert resultado.id == papel.id
    assert resultado.permissoes == permissoes

    mock_hierarquia.verificar_hierarquia_papel.assert_called_once_with(
        user_gerente, papel
    )


def test_buscar_papel_detalhes_retorna_none(
    rbac_service, mock_rbac_repo, mock_hierarquia, user_gerente
):
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = None

    with pytest.raises(NotFoundError, match='Papel nao encontrado no banco.'):
        rbac_service.buscar_papel_detalhes(user_gerente, 9)

    mock_hierarquia.verificar_hierarquia_papel.assert_not_called()


def test_verificar_papel_nao_encontrado(rbac_service):
    papel = None
    with pytest.raises(NotFoundError, match='Papel nao encontrado.'):
        rbac_service._verificar_papel(papel)


def test_verificar_papel_protegido(rbac_service, papel):
    papel.protegido = True
    with pytest.raises(BusinessRuleError, match='Papel protegido pelo sistema.'):
        rbac_service._verificar_papel(papel)


def test_deletar_papel(
    rbac_service, mock_rbac_repo, mock_hierarquia, papel, user_gerente
):
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel
    mock_rbac_repo.existe_usuarios_papel.return_value = False

    rbac_service.deletar_papel(user_gerente, papel.id)

    mock_rbac_repo.buscar_papel_com_permissoes.assert_called_once_with(papel.id)
    mock_hierarquia.verificar_hierarquia_papel.assert_called_once_with(
        user_gerente, papel
    )
    mock_rbac_repo.deletar_papel.assert_called_once_with(papel)
    mock_rbac_repo.existe_usuarios_papel.assert_called_once_with(papel)


def test_deletar_papel_vinculado_a_usuario(
    rbac_service, mock_rbac_repo, mock_hierarquia, papel, user_gerente
):
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel
    mock_rbac_repo.existe_usuarios_papel.return_value = True
    with pytest.raises(
        BusinessRuleError,
        match='Nao e possível excluir um papel que esta associado a usuários.',
    ):
        rbac_service.deletar_papel(user_gerente, papel.id)

    mock_rbac_repo.buscar_papel_com_permissoes.assert_called_once_with(papel.id)
    mock_hierarquia.verificar_hierarquia_papel.assert_called_once_with(
        user_gerente, papel
    )
    mock_rbac_repo.deletar_papel.assert_not_called()
    mock_rbac_repo.existe_usuarios_papel.assert_called_once_with(papel)


def test_editar_permissoes(
    rbac_service, mock_rbac_repo, mock_hierarquia, papel, permissoes, user_gerente
):
    perm_ids = [perm.id for perm in permissoes]
    papel.permissoes = []

    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel
    mock_rbac_repo.buscar_permissoes_id.return_value = permissoes
    mock_rbac_repo.editar_papel.return_value = papel

    resultado = rbac_service.editar_permissoes(
        user_gerente, papel.id, permissoes_ids=perm_ids
    )

    assert resultado == papel
    assert papel.permissoes == permissoes
    mock_rbac_repo.buscar_papel_com_permissoes.assert_called_once_with(papel.id)
    mock_hierarquia.verificar_hierarquia_papel.assert_called_once_with(
        user_gerente, papel
    )
    mock_hierarquia.verificar_permissoes_delegaveis.assert_called_once_with(
        user_gerente, permissoes
    )
    mock_rbac_repo.buscar_permissoes_id.assert_called_once_with(perm_ids)
    mock_rbac_repo.editar_papel.assert_called_once_with(papel)


def test_editar_permissoes_com_permissoes_duplicadas(
    rbac_service, mock_rbac_repo, papel, user_gerente
):
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel
    ids = [1, 1, 2, 3, 3]

    with pytest.raises(ValidationError, match='Existem permissões duplicadas.'):
        rbac_service.editar_permissoes(user_gerente, papel.id, permissoes_ids=ids)


def test_editar_permissoes_ids_permissoes_nao_encontrados(
    rbac_service, mock_rbac_repo, papel, user_gerente
):
    ids = [1, 2, 3, 99]
    ids_encontrados = [1, 2, 3]
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel
    mock_rbac_repo.buscar_permissoes_id.return_value = ids_encontrados

    with pytest.raises(
        NotFoundError, match='Uma ou mais permissões nao foram encontradas.'
    ):
        rbac_service.editar_permissoes(user_gerente, papel.id, permissoes_ids=ids)


def test_editar_infos_papeis(
    rbac_service, mock_rbac_repo, mock_hierarquia, papel, user_gerente
):
    nome = 'novo nome'
    descricao = 'nova descricao'
    nivel = 10
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel
    mock_rbac_repo.buscar_papel_nome.return_value = None
    mock_rbac_repo.editar_papel.return_value = papel

    resultado = rbac_service.editar_info_papel(
        user_gerente, papel.id, nome=nome, descricao=descricao, nivel=nivel
    )

    assert resultado.id == papel.id
    assert resultado.nome == nome
    assert resultado.descricao == descricao
    mock_hierarquia.verificar_hierarquia_papel.assert_called_once_with(
        user_gerente, papel
    )


def test_editar_infos_nada_informado(rbac_service, user_gerente):
    with pytest.raises(
        BusinessRuleError, match='Informe ao menos um campo para editar'
    ):
        rbac_service.editar_info_papel(user_gerente, 99)


def test_editar_infos_ja_existe(
    rbac_service, mock_rbac_repo, mock_hierarquia, papel, user_gerente
):
    papel_editar = Papel(nome='Estoquista')
    papel_editar.id = 2
    mock_rbac_repo.buscar_papel_com_permissoes.return_value = papel_editar
    mock_rbac_repo.buscar_papel_nome.return_value = papel

    with pytest.raises(ConflictError, match='Ja existe um papel com esse nome.'):
        rbac_service.editar_info_papel(user_gerente, papel_editar.id, nome=papel.nome)

    mock_hierarquia.verificar_hierarquia_papel.assert_called_once_with(
        user_gerente, papel_editar
    )


def test_listar_permissoes(
    rbac_service, mock_rbac_repo, mock_hierarquia, user_gerente, permissoes
):
    permissoes_do_usuario = permissoes[:2]
    user_gerente.papeis[0].permissoes = permissoes_do_usuario
    mock_rbac_repo.listar_permissoes.return_value = permissoes
    mock_hierarquia.filtrar_permissoes_visiveis.return_value = permissoes_do_usuario

    resultado = rbac_service.listar_permissoes(user_gerente)

    assert resultado == permissoes_do_usuario

    mock_rbac_repo.listar_permissoes.assert_called_once()
    mock_hierarquia.filtrar_permissoes_visiveis.assert_called_once_with(
        user_gerente, permissoes
    )
