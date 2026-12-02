from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models import Permissao


class RbacRepository:
    def __init__(self, session: Session):
        self.session = session

    def listar_permissoes(self) -> list[Permissao]:
        permissoes = self.session.scalars(select(Permissao))

        return list(permissoes)

    def adicionar_permissoes(self, permissoes: Permissao) -> None:
        self.session.add_all(permissoes)

    def deletar_permissoes(self, permissoes: Permissao) -> None:
        self.session.delete_all(permissoes)
