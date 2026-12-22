import pytest

from src.core.exceptions import PermissionDeniedError


def test_obter_maior_nivel(hierarquia_service, user_funcionario):
    resultado = hierarquia_service._obter_maior_nivel(user_funcionario)

    assert resultado == 10


def test_obter_maior_nivel_sem_papel(hierarquia_service, user_funcionario):
    user_funcionario.papeis = []

    with pytest.raises(
        PermissionDeniedError, match='Usuário nao possui papeis atribuídos.'
    ):
        hierarquia_service._obter_maior_nivel(user_funcionario)


def test_verificar_hierarquia_entre_usuarios(
    hierarquia_service, user_funcionario, user_gerente
):
    resultado = hierarquia_service.verificar_hierarquia_usuario(
        user_gerente, user_funcionario
    )

    assert resultado is None


def test_verificar_hierarquia_usuario_alvo_nao_tem_papeis(
    hierarquia_service, user_funcionario, user_gerente
):
    user_funcionario.papeis = []
    resultado = hierarquia_service.verificar_hierarquia_usuario(
        user_gerente, user_funcionario
    )

    assert resultado is None


def test_verifiar_hierarquia_usuario_alvo_nivel_maior(
    hierarquia_service, user_funcionario, user_gerente
):

    with pytest.raises(
        PermissionDeniedError, match='Sem permissão para gerenciar este usuário.'
    ):
        hierarquia_service.verificar_hierarquia_usuario(user_funcionario, user_gerente)


def test_verificar_atribuicao_papeis(
    hierarquia_service, user_gerente, papel_funcionario
):
    papeis = [papel_funcionario]
    resultado = hierarquia_service.verificar_atribuicao_papeis(user_gerente, papeis)

    assert resultado is None


def test_verificar_atribuicao_nenhum_papel(hierarquia_service, user_gerente):
    papeis = []
    resultado = hierarquia_service.verificar_atribuicao_papeis(user_gerente, papeis)

    assert resultado is None


def test_verificar_atribuicao_de_papel_superior_igual(
    hierarquia_service, user_gerente, papel_gerente
):
    papeis = [papel_gerente]

    with pytest.raises(
        PermissionDeniedError,
        match='Sem permissão para atribuir um papel de nível igual ou superior ao seu.',
    ):
        hierarquia_service.verificar_atribuicao_papeis(user_gerente, papeis)


def test_verificar_hierarquia_papel(
    hierarquia_service, user_gerente, papel_funcionario
):
    resultado = hierarquia_service.verificar_hierarquia_papel(
        user_gerente, papel_funcionario
    )

    assert resultado is None


def test_verificar_hierarquia_papel_nivel_menor_iguaL(
    hierarquia_service, user_funcionario, papel_gerente
):
    with pytest.raises(
        PermissionDeniedError,
        match='Sem permissão para gerenciar um papel '
        'de nível igual ou superior ao seu.',
    ):
        hierarquia_service.verificar_hierarquia_papel(user_funcionario, papel_gerente)


def test_verificar_criacao_papel(hierarquia_service, user_gerente):
    nivel = 10

    resultado = hierarquia_service.verificar_criacao_papel(user_gerente, nivel)

    assert resultado is None


def test_verificar_criacao_papel_nivel_superior_ou_igual(
    hierarquia_service, user_gerente
):
    nivel = 80

    with pytest.raises(
        PermissionDeniedError,
        match='Sem permissão para criar um papel de nível igual ou superior ao seu.',
    ):
        hierarquia_service.verificar_criacao_papel(user_gerente, nivel)


def test_verificar_edicao_nivel_papel(
    hierarquia_service, user_gerente, papel_funcionario
):
    novo_nivel = 30

    resultado = hierarquia_service.verificar_edicao_nivel_papel(
        user_gerente, papel_funcionario, novo_nivel
    )

    assert resultado is None


def test_verificar_edicao_nivel_papel_editar_maior_ou_igual(
    hierarquia_service, user_funcionario, papel_gerente
):
    novo_nivel = 10
    with pytest.raises(
        PermissionDeniedError,
        match='Sem permissão para editar um papel de nível igual ou superior ao seu.',
    ):
        hierarquia_service.verificar_edicao_nivel_papel(
            user_funcionario, papel_gerente, novo_nivel
        )


def test_verificar_editar_nivel_papel_novo_nivel_maior(
    hierarquia_service, user_gerente, papel_funcionario
):
    novo_nivel = 70

    with pytest.raises(
        PermissionDeniedError,
        match='O novo nível nao pode ser igual ou superior ao seu.',
    ):
        hierarquia_service.verificar_edicao_nivel_papel(
            user_gerente, papel_funcionario, novo_nivel
        )


def test_verificar_permissoes_delegaveis(hierarquia_service, user_gerente, permissoes):
    user_gerente.papeis[0].permissoes = permissoes

    resultado = hierarquia_service.verificar_permissoes_delegaveis(
        user_gerente, permissoes
    )

    assert resultado is None


def test_verificar_permissoes_delegaveis_sem_ter_permissao(
    hierarquia_service, user_gerente, permissoes
):

    with pytest.raises(
        PermissionDeniedError, match='Sem permissão para delegar estas permissões:'
    ):
        hierarquia_service.verificar_permissoes_delegaveis(user_gerente, permissoes)


def test_filtrar_papeis_visiveis(
    hierarquia_service, user_gerente, papel_funcionario, papel_gerente
):
    papeis = [papel_funcionario, papel_gerente]
    papeis_esperado = [papel_funcionario]

    resultado = hierarquia_service.filtrar_papeis_visiveis(user_gerente, papeis)

    assert resultado == papeis_esperado


def test_filtrar_usuario_visiveis(hierarquia_service, user_gerente, user_funcionario):
    usuarios = [user_funcionario, user_gerente]
    usuarios_esperado = [user_funcionario]

    resultado = hierarquia_service.filtrar_usuarios_visiveis(user_gerente, usuarios)

    assert resultado == usuarios_esperado


def test_filtrar_permissoes_visiveis_para_usuario(
    hierarquia_service, user_gerente, permissoes
):
    permissoes_do_usuario = permissoes[:2]
    user_gerente.papeis[0].permissoes = permissoes_do_usuario

    resultado = hierarquia_service.filtrar_permissoes_visiveis(user_gerente, permissoes)

    assert resultado == permissoes_do_usuario
