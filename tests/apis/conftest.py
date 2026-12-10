import pytest
from fastapi.testclient import TestClient
from pytest_mock import MockerFixture

from src.api.app import app
from src.api.dependencies.services import (
    get_autenticacao_service,
    get_cliente_service,
    get_estoque_service,
    get_rbac_service,
    get_usuario_service,
    get_venda_service,
)
from src.api.security import criar_token
from src.database.database import get_db
from src.enums import PermissaoCodigo
from src.models import Papel, Permissao
from src.services.autenticacao import AutenticacaoService
from src.services.cliente import ClienteService
from src.services.estoque import EstoqueService
from src.services.rbac import RbacService
from src.services.usuario import UsuarioService
from src.services.venda import VendaService
from src.settings import Settings
from tests.estoque.conftest import MovFactory
from tests.usuarios.conftest import UserFactory


@pytest.fixture
def client_api(session):
    def get_db_override():
        return session

    with TestClient(app) as client:
        app.dependency_overrides[get_db] = get_db_override
        yield client

    app.dependency_overrides.clear()


@pytest.fixture
def settings():
    return Settings()


@pytest.fixture
def permissoes(session):
    permissoes = [
        Permissao(
            codigo=permissao.value,
            descricao=permissao.descricao,
        )
        for permissao in PermissaoCodigo
    ]
    session.add_all(permissoes)
    session.commit()

    return permissoes


@pytest.fixture
def papel_admin(session, permissoes):
    admin = Papel(nome='Admin', permissoes=permissoes, nivel=100)
    session.add(admin)
    session.commit()
    session.refresh(admin)

    return admin


@pytest.fixture
def papel_gerente(session, permissoes):
    gerente = Papel(nome='Gerente', permissoes=permissoes, nivel=50)
    session.add(gerente)
    session.commit()
    session.refresh(gerente)

    return gerente


@pytest.fixture
def admin(session, papel_admin):
    senha_limpa = 'senha'
    usuario = UserFactory(
        senha=AutenticacaoService.gerar_senha_hash(senha_limpa),
        papeis=[papel_admin],
    )

    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    usuario.senha_limpa = senha_limpa

    return usuario


@pytest.fixture
def funcionario(session):
    senha_limpa = 'senha'

    usuario = UserFactory(
        senha=AutenticacaoService.gerar_senha_hash(senha_limpa),
        papeis=[Papel(nome='Funcionario', nivel=10)],
    )

    session.add(usuario)
    session.commit()
    session.refresh(usuario)

    usuario.senha_limpa = senha_limpa

    return usuario


@pytest.fixture
def funcionario_inativo(session):
    senha_limpa = 'senha'

    usuario = UserFactory(
        senha=AutenticacaoService.gerar_senha_hash(senha_limpa),
        papeis=[Papel(nome='Funcionario')],
        ativo=False,
    )

    session.add(usuario)
    session.commit()
    session.refresh(usuario)

    usuario.senha_limpa = senha_limpa

    return usuario


@pytest.fixture
def movimentacao(session, admin, produto_db):
    movimentacao = MovFactory(id_usuario=admin.id, id_produto=produto_db.id)

    session.add(movimentacao)
    session.commit()
    session.refresh(movimentacao)

    return movimentacao


@pytest.fixture
def token_falso():
    token = criar_token(99)
    return token


@pytest.fixture
def token_admin(client_api, admin):
    response = client_api.post(
        '/autenticacao/login',
        data={'username': admin.id, 'password': admin.senha_limpa},
    )

    return response.json()['access_token']


@pytest.fixture
def token_funcionario(client_api, funcionario):
    response = client_api.post(
        '/autenticacao/login',
        data={
            'username': funcionario.id,
            'password': funcionario.senha_limpa,
        },
    )

    return response.json()['access_token']


@pytest.fixture
def mock_auth_service(mocker: MockerFixture):
    mock_autenticacao = mocker.MagicMock(spec=AutenticacaoService)

    app.dependency_overrides[get_autenticacao_service] = lambda: mock_autenticacao

    yield mock_autenticacao

    app.dependency_overrides.clear()


@pytest.fixture
def mock_usuario_service_api(mocker: MockerFixture):
    mock_service = mocker.MagicMock(spec=UsuarioService)

    app.dependency_overrides[get_usuario_service] = lambda: mock_service

    yield mock_service

    app.dependency_overrides.clear()


@pytest.fixture
def mock_cliente_service_api(mocker: MockerFixture):
    mock_service = mocker.MagicMock(spec=ClienteService)

    app.dependency_overrides[get_cliente_service] = lambda: mock_service

    yield mock_service

    app.dependency_overrides.clear()


@pytest.fixture
def mock_venda_service_api(mocker: MockerFixture):
    mock_service = mocker.MagicMock(spec=VendaService)

    app.dependency_overrides[get_venda_service] = lambda: mock_service

    yield mock_service

    app.dependency_overrides.clear()


@pytest.fixture
def mock_estoque_service_api(mocker: MockerFixture):
    mock_service = mocker.MagicMock(spec=EstoqueService)

    app.dependency_overrides[get_estoque_service] = lambda: mock_service

    yield mock_service

    app.dependency_overrides.clear()


@pytest.fixture
def mock_rbac_service_api(mocker: MockerFixture):
    mock_service = mocker.MagicMock(spec=RbacService)

    app.dependency_overrides[get_rbac_service] = lambda: mock_service

    yield mock_service

    app.dependency_overrides.clear()
