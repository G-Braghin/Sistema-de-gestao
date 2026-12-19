from src.enums import PermissaoCodigo
from src.models import Papel, Permissao


def test_listar_permissoes_banco(rbac_repository, permissoes_db):
    resultado = rbac_repository.listar_permissoes()

    assert {permissao.codigo for permissao in resultado} == {
        permissao.value for permissao in PermissaoCodigo
    }


def test_adicionar_permissoes_banco(rbac_repository):
    permissoes = [
        Permissao(codigo='usuario:criar'),
        Permissao(codigo='usuario:listar', descricao='Permite listar'),
    ]

    rbac_repository.adicionar_permissoes(permissoes)

    resultado = {
        permissao.codigo: permissao.descricao
        for permissao in rbac_repository.listar_permissoes()
    }

    assert resultado == {
        'usuario:criar': None,
        'usuario:listar': 'Permite listar',
    }


def test_deletar_permissoes_banco(rbac_repository, permissoes_db):

    rbac_repository.deletar_permissoes(permissoes_db)

    resultado = rbac_repository.listar_permissoes()

    assert resultado == []


def test_buscar_permissoes_codigos_banco(rbac_repository, permissoes_db):
    codigos = ['usuario:listar', 'usuario:criar']

    resultado = rbac_repository.buscar_permissoes_codigos(codigos)

    assert resultado[0].codigo in codigos
    assert resultado[1].codigo in codigos
    assert resultado[0].descricao is not None
    assert resultado[0].id is not None


def test_criar_papel_banco(rbac_repository, permissoes_db):
    papel = Papel(
        nome='Funcao',
        descricao='Uma descricao',
        permissoes=[permissoes_db[1]],
    )

    resultado = rbac_repository.criar_papel(papel)

    assert resultado.id is not None
    assert resultado.permissoes == [permissoes_db[1]]
    assert resultado.nome == 'Funcao'
    assert resultado.descricao == 'Uma descricao'
    assert resultado.protegido is False


def test_buscar_papel_banco(rbac_repository, papel_db):
    resultado = rbac_repository.buscar_papel_nome(papel_db.nome)

    assert resultado.nome == papel_db.nome
    assert resultado.id == papel_db.id
    assert resultado.protegido == papel_db.protegido
    assert resultado.descricao == papel_db.descricao


def test_listar_papeis_banco(rbac_repository, papel_db):
    resultado = rbac_repository.listar_papeis()

    assert papel_db in resultado
    assert resultado[0].id == papel_db.id
    assert resultado[0].nome == papel_db.nome
    assert resultado[0].descricao == papel_db.descricao


def test_buscar_papel_com_permissoes_banco(rbac_repository, papel_db, permissoes_db):
    papel_db.permissoes = permissoes_db
    resultado = rbac_repository.buscar_papel_com_permissoes(papel_db.id)

    assert resultado == papel_db
    assert resultado.id == papel_db.id
    assert resultado.nome == papel_db.nome
    assert resultado.descricao == papel_db.descricao
    assert resultado.permissoes == permissoes_db


def test_buscar_permissoes_id_banco(rbac_repository, permissoes_db):
    ids = [perm.id for perm in permissoes_db]
    resultado = rbac_repository.buscar_permissoes_id(ids)

    assert resultado == permissoes_db


def test_buscar_permissoes_com_nenhum_id(rbac_repository):
    resultado = rbac_repository.buscar_permissoes_id([])

    assert resultado == []


def test_editar_papel_banco(rbac_repository, papel_db, permissoes_db):
    papel_db.nome = 'novo nome'
    papel_db.descricao = 'nova descricao'
    papel_db.permissoes = permissoes_db
    resultado = rbac_repository.editar_papel(papel_db)

    assert resultado.nome == 'novo nome'
    assert resultado.descricao == 'nova descricao'
    assert resultado.permissoes == permissoes_db


def test_detelar_papel_banco(rbac_repository, papel_db):

    rbac_repository.deletar_papel(papel_db)
    resultado = rbac_repository.listar_papeis()

    assert papel_db not in resultado
    assert resultado == []


def test_buscar_papeis_por_ids(rbac_repository, papel_db):
    resultado = rbac_repository.buscar_papeis_ids([papel_db.id])

    assert papel_db in resultado
    assert resultado[0] == papel_db
    assert resultado[0].id == papel_db.id


def test_buscar_papeis_por_ids_sem_id_retornar_listar_vazia(rbac_repository):
    resultado = rbac_repository.buscar_papeis_ids([])

    assert not resultado


def test_existe_usuarios_papel_banco(rbac_repository, usuario_db):
    papel = usuario_db.papeis[0]
    resultado = rbac_repository.existe_usuarios_papel(papel)

    assert resultado is True


def test_nao_existe_usuarios_papel_banco(rbac_repository, papel_db):
    resultado = rbac_repository.existe_usuarios_papel(papel_db)

    assert resultado is False
