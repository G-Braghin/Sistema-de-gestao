import pytest


def test_obter_maior_nivel(hierarquia_service, user_funcionario):
    resultado = hierarquia_service._obter_maior_nivel(user_funcionario)

    assert resultado == 10


def test_obter_maior_nivel_sem_papel(hierarquia_service, user_funcionario):
    user_funcionario.papeis = []

    with pytest.raises(PermissionError, match='Usuario nao possui papeis atribuidos.'):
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
        PermissionError, match='Sem permissao para gerenciar este usuario.'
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
        PermissionError,
        match='Voce nao pode atribuir um papel de nivel igual ou superior ao seu.',
    ):
        hierarquia_service.verificar_atribuicao_papeis(user_gerente, papeis)
