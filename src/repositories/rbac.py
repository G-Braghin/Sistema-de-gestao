from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from src.models import Papel, Permissao


class RbacRepository:
    def __init__(self, session: Session):
        self.session = session

    def listar_permissoes(self) -> list[Permissao]:
        """Metodo para listar permissoes do banco."""
        permissoes = self.session.scalars(select(Permissao).order_by(Permissao.codigo))
        return list(permissoes)

    def adicionar_permissoes(self, permissoes: list[Permissao]) -> None:
        """Metodo para adicionar permissoes ao banco."""
        self.session.add_all(permissoes)

    def deletar_permissoes(self, permissoes: list[Permissao]) -> None:
        """Metodo para deletar permissoes do banco."""
        self.session.delete_all(permissoes)

    def buscar_permissoes_codigos(self, codigos: set[str]) -> list[Permissao]:
        """Buscas as permissoes pelo codigo no banco."""
        codigos_banco = self.session.scalars(
            select(Permissao).where(Permissao.codigo.in_(codigos))
        )
        return list(codigos_banco)

    def buscar_permissoes_id(self, ids: list[int]) -> list[Permissao]:
        """Buscar permissoes pelo ID no banco."""
        if not ids:
            return []
        permissoes = self.session.scalars(
            select(Permissao).where(Permissao.id.in_(ids))
        )
        return list(permissoes)

    def criar_papel(self, papel: Papel) -> Papel:
        """Metodo para criar papel no banco."""
        self.session.add(papel)
        self.session.flush()
        return papel

    def buscar_papel_nome(self, nome: str) -> Papel | None:
        """Metodo para buscar papel pelo nome no banco."""
        papel = self.session.scalar(select(Papel).where(Papel.nome == nome))
        return papel

    def listar_papeis(self) -> list[Papel]:
        """Metodo para listar papeis registrados no sistema banco."""
        papeis = self.session.scalars(select(Papel).order_by(Papel.nome))
        return list(papeis)

    def buscar_papel_com_permissoes(self, papel_id) -> Papel | None:
        """Metodo para buscar papel pelo id com suas permissoes."""
        papel = self.session.scalar(
            select(Papel)
            .where(Papel.id == papel_id)
            .options(selectinload(Papel.permissoes))
        )
        return papel

    def buscar_papeis_ids(self, ids: list[int]) -> list[Papel]:
        """Metodo para buscar uma lista de papeis pelos IDs no banco."""
        if not ids:
            return []
        papeis = self.session.scalars(select(Papel).where(Papel.id.in_(ids)))
        return list(papeis)

    def editar_papel(self, papel: Papel) -> Papel:
        """Metodo para editar papel enviado ao banco."""
        self.session.add(papel)
        self.session.flush()
        return papel

    def deletar_papel(self, papel: Papel) -> None:
        """Metodo para deletar papel no banco."""
        self.session.delete(papel)
        self.session.flush()

    def existe_usuarios_papel(self, papel: Papel) -> bool:
        """Metodo para verificar se existe usuarios com certo papel no banco."""
        query = select(Papel.usuarios.any()).where(Papel.id == papel.id)
        return bool(self.session.scalar(query))
