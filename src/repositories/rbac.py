from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models import Papel, Permissao


class RbacRepository:
    def __init__(self, session: Session):
        self.session = session

    def listar_permissoes(self) -> list[Permissao]:
        """Metodo para listar permissoes do banco."""
        permissoes = self.session.scalars(select(Permissao).order_by(Permissao.codigo))

        return list(permissoes)

    def adicionar_permissoes(self, permissoes: Permissao) -> None:
        """Metodo para adicionar permissoes ao banco."""
        self.session.add_all(permissoes)

    def deletar_permissoes(self, permissoes: Permissao) -> None:
        """Metodo para deletar permissoes do banco."""
        self.session.delete_all(permissoes)

    def buscar_permissoes_codigos(self, codigos: set[str]) -> list[Permissao]:
        """Buscas as permissoes pelo codigo no banco"""
        codigos_banco = self.session.scalars(
            select(Permissao).where(Permissao.codigo.in_(codigos))
        )
        return list(codigos_banco)

    def criar_papel(self, papel: Papel) -> Papel:
        """Metodo para criar papel no banco."""
        self.session.add(papel)
        self.session.flush()

        return papel

    def buscar_papel_nome(self, nome: str) -> Papel | None:
        """Metodo para buscar papel pelo nome no banco"""
        papel = self.session.scalar(select(Papel).where(Papel.nome == nome))

        return papel
