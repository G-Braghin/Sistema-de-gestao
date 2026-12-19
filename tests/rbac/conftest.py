import pytest
from pytest_mock import MockerFixture

from src.enums import PermissaoCodigo
from src.models import Papel, Permissao
from src.repositories.rbac import RbacRepository
from src.services.hierarquia import HierarquiaService
from src.services.rbac import RbacService


@pytest.fixture
def permissoes_db(session, permissoes):
    session.add_all(permissoes)
    session.flush()

    return permissoes


@pytest.fixture
def papel_db(session):
    papel = Papel(nome='Funcionario', nivel=10)
    session.add(papel)
    session.flush()

    return papel


@pytest.fixture
def permissoes():
    permissoes = [
        Permissao(codigo=permissao.value, descricao=permissao.descricao)
        for permissao in PermissaoCodigo
    ]
    for i, perm in enumerate(permissoes, start=1):
        perm.id = i
    return permissoes


@pytest.fixture
def papel():
    papel = Papel(nome='Funcionario', nivel=10)
    papel.id = 1

    return papel


@pytest.fixture
def rbac_repository(session):
    return RbacRepository(session)


@pytest.fixture
def mock_rbac_repo(mocker: MockerFixture):
    return mocker.MagicMock(spec=RbacRepository)


@pytest.fixture
def rbac_service(mock_rbac_repo, mock_hierarquia):
    return RbacService(mock_rbac_repo, mock_hierarquia)


@pytest.fixture
def hierarquia_service():
    return HierarquiaService()


@pytest.fixture
def mock_hierarquia(mocker: MockerFixture):
    return mocker.MagicMock(spec=HierarquiaService)
