import factory
import pytest
from pytest_mock import MockerFixture

from src.models import Usuario
from src.repositories.rbac import RbacRepository
from src.repositories.usuario import UsuarioRepository
from src.services.autenticacao import AutenticacaoService
from src.services.hierarquia import HierarquiaService
from src.services.usuario import UsuarioService


class UserFactory(factory.Factory):
    class Meta:
        model = Usuario

    nome = factory.Faker('name')
    senha = factory.Faker('password')
    papeis = []
    ativo = True


@pytest.fixture
def user_repository(session):
    return UsuarioRepository(session)


@pytest.fixture
def user_service(user_repository_mock, user_auth_mock, mock_rbac_repo, mock_hierarquia):
    return UsuarioService(
        user_repository_mock, user_auth_mock, mock_rbac_repo, mock_hierarquia
    )


@pytest.fixture
def user_auth(user_repository_mock):
    return AutenticacaoService(user_repository_mock)


@pytest.fixture
def user_repository_mock(mocker: MockerFixture):
    return mocker.MagicMock(spec=UsuarioRepository)


@pytest.fixture
def user_auth_mock(mocker: MockerFixture):
    return mocker.MagicMock(spec=AutenticacaoService)


@pytest.fixture
def mock_rbac_repo(mocker: MockerFixture):
    return mocker.MagicMock(spec=RbacRepository)


@pytest.fixture
def mock_hierarquia(mocker: MockerFixture):
    return mocker.MagicMock(spec=HierarquiaService)


def usuario_criar(**kwargs):
    senha_limpa = 'senha-limpa'
    usuario = UserFactory(
        senha=AutenticacaoService.gerar_senha_hash(senha_limpa), **kwargs
    )
    usuario.id = 10
    usuario.senha_limpa = senha_limpa
    return usuario


@pytest.fixture
def usuario():
    return usuario_criar()
