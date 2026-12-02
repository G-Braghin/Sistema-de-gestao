from sqlalchemy.orm import Session

from src.database.database import get_session
from src.repositories.rbac import RbacRepository
from src.services.rbac import RbacService


def criar_permimissoes(session: Session):
    rbac_repository = RbacRepository(session)
    rbac_service = RbacService(rbac_repository)

    return rbac_service.sincronizar_permissoes()


def main():
    with get_session() as session:
        resumo = criar_permimissoes(session)

    print(resumo)


if __name__ == '__main__':
    main()
