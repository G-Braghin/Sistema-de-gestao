from src.enums import PermissaoCodigo
from src.models import Papel, Permissao, Usuario
from tests.usuarios.conftest import UserFactory


def test_buscar_por_id_detalhes(user_repository):
    permissao = Permissao(
        codigo=PermissaoCodigo.CLIENTE_LISTAR.value,
        descricao=PermissaoCodigo.CLIENTE_LISTAR.descricao,
    )
    papel = Papel(nome='Gerente', permissoes=[permissao])
    usuario = UserFactory.create(
        nome='test',
        senha='senha',
        papeis=[papel],
    )

    usuario = user_repository.criar(usuario)
    usuario_id = usuario.id

    usuario_buscado = user_repository.buscar_por_id_detalhes(usuario_id)

    assert usuario_buscado is not None
    assert len(usuario_buscado.papeis) == 1
    assert usuario_buscado.papeis[0].nome == 'Gerente'
    assert [p.codigo for p in usuario_buscado.papeis[0].permissoes] == [
        PermissaoCodigo.CLIENTE_LISTAR.value
    ]


def test_criar_e_buscar_usuario(user_repository):
    usuario = UserFactory.create(nome='test', senha='senha')
    usuario_criado = user_repository.criar(usuario)

    assert usuario_criado.id is not None

    usuario_buscado = user_repository.buscar_por_id(usuario_criado.id)

    assert usuario_buscado.id == usuario_criado.id
    assert usuario_buscado is not None
    assert usuario_buscado.nome == 'test'
    assert usuario_buscado.senha == 'senha'
    assert usuario_buscado.papeis == usuario.papeis
    assert usuario_buscado.ativo is True


def test_atualizar_usuario(user_repository, usuario_db: Usuario):
    usuario_db.nome = 'nome atualizado'
    usuario_db.papeis = [Papel(nome='Gerente')]
    usuario_db.ativo = False

    user_repository.atualizar(usuario_db)
    usuario_atualizado = user_repository.buscar_por_id(usuario_db.id)
    assert usuario_atualizado.nome == 'nome atualizado'
    assert usuario_atualizado.papeis[0].nome == 'Gerente'
    assert usuario_atualizado.ativo is False


def test_buscar_usuario_inexistente(user_repository):
    usuario = user_repository.buscar_por_id(999999)

    assert usuario is None


def test_listar_usuarios_ativos(user_repository, session):
    user_ativo = UserFactory.create(ativo=True)
    user_inativo = UserFactory.create(ativo=False)
    session.add_all([user_ativo, user_inativo])
    session.flush()

    resultado = user_repository.listar()

    assert len(resultado) == 1
    assert resultado[0].nome == user_ativo.nome
    assert resultado[0].ativo


def test_listar_usuarios_desativados(user_repository, session):
    user_ativo = UserFactory.create(ativo=True)
    user_inativo = UserFactory.create(ativo=False)

    session.add_all([user_ativo, user_inativo])
    session.flush()

    resultado = user_repository.listar(False)

    assert len(resultado) == 1
    assert resultado[0].nome == user_inativo.nome
    assert not resultado[0].ativo


def test_nao_existe_usuario_papel(user_repository):
    resultado = user_repository.existe_usuario_papel('Funcionario')
    assert not resultado


def test_existe_usuario_papel(user_repository, usuario_db):

    resultado = user_repository.existe_usuario_papel('Funcionario')
    assert resultado
