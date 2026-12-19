from contextlib import contextmanager
from datetime import datetime

import pytest
from pytest_mock import MockerFixture
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from testcontainers.community.postgres import PostgresContainer

from src.models import Base, Papel
from src.repositories.cliente import ClienteRepository
from src.repositories.produto import ProdutoRepository
from src.services.estoque import EstoqueService
from tests.clientes.conftest import ClienteFatory
from tests.produtos.conftest import ProductFactory
from tests.usuarios.conftest import UserFactory
from tests.vendas.conftest import VendaFactory, VendaItensFactory


@pytest.fixture(scope='session')
def db_container():
    with PostgresContainer('postgres:latest', driver='psycopg') as postgres:
        yield postgres


@pytest.fixture(scope='session')
def engine(db_container):
    engine = create_engine(db_container.get_connection_url())
    try:
        Base.metadata.create_all(engine)
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def session(engine):
    conn = engine.connect()
    try:
        transacao = conn.begin()
        session = Session(conn)
        try:
            yield session
        finally:
            session.close()
            transacao.rollback()
    finally:
        conn.close()


@pytest.fixture
def papel_gerente():
    gerente = Papel(nome='Gerente', nivel=50)
    gerente.id = 2
    return gerente


@pytest.fixture
def papel_funcionario():
    funcionario = Papel(nome='Funcionario', nivel=10)
    funcionario.id = 3

    return funcionario


# Definindo fixture de usuario logado
@pytest.fixture
def user_funcionario(papel_funcionario):
    user = UserFactory(papeis=[papel_funcionario])
    user.id = 100
    return user


@pytest.fixture
def user_gerente(papel_gerente):
    user = UserFactory(papeis=[papel_gerente])
    user.id = 99
    return user


@pytest.fixture
def produto():
    product = ProductFactory()
    product.id = 99
    return product


@pytest.fixture
def cliente():
    client = ClienteFatory()
    client.id = 99
    return client


# Definindo Fixture para testes que dependende de algo no banco
@pytest.fixture
def usuario_db(session):
    user_db = UserFactory(papeis=[Papel(nome='Funcionario', nivel=10)])
    session.add(user_db)
    session.flush()

    return user_db


@pytest.fixture
def produto_db(session):
    product_db = ProductFactory()
    session.add(product_db)
    session.commit()
    session.refresh(product_db)

    return product_db


@pytest.fixture
def cliente_db(session):
    client_db = ClienteFatory()
    session.add(client_db)
    session.commit()
    session.refresh(client_db)

    return client_db


@pytest.fixture
def venda(session, cliente_db, usuario_db, produto_db):

    venda = VendaFactory(
        id_usuario=usuario_db.id,
        id_cliente=cliente_db.id,
        itens=[VendaItensFactory(id_produto=produto_db.id)],
    )
    session.add(venda)
    session.commit()
    session.flush()

    return venda


# Definindo uma meneira de simular um horario para os testes
@contextmanager
def _mock_db_time(*, model, time=datetime(2026, 10, 10)):
    def fake_time_hook(mapper, connection, target):
        if hasattr(target, 'created_at'):
            target.created_at = time

    event.listen(model, 'before_insert', fake_time_hook)

    yield time

    event.remove(model, 'before_insert', fake_time_hook)


@pytest.fixture
def mock_db_time():
    return _mock_db_time


# Alguns mocks que sao usados em outros testes
@pytest.fixture
def product_repository_mock(mocker: MockerFixture):
    return mocker.MagicMock(spec=ProdutoRepository)


@pytest.fixture
def client_repository_mock(mocker: MockerFixture):
    return mocker.MagicMock(spec=ClienteRepository)


@pytest.fixture
def mock_estoque_service(mocker: MockerFixture):
    return mocker.MagicMock(spec=EstoqueService)
