from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from src.models import Papel, Usuario


class UsuarioRepository:
    def __init__(self, session: Session):
        self.session = session

    def buscar_por_id(self, id_usuario: int) -> Usuario:
        """Metodo para buscar informacoes basicas de usuario no banco."""
        usuario = self.session.scalar(select(Usuario).where(Usuario.id == id_usuario))
        return usuario

    def criar(self, usuario: Usuario) -> Usuario:
        """Metodo para criar usuario no banco."""
        self.session.add(usuario)
        self.session.flush()
        return usuario

    def atualizar(self, usuario: Usuario) -> Usuario | None:
        """Metodo para atualizar informacoes de usuario."""
        self.session.add(usuario)

        return usuario

    def listar(self, status_ativo: bool = True) -> list[Usuario]:
        """Metodo para listar usuarios no banco."""
        query = select(Usuario).where(Usuario.ativo == status_ativo)
        query = query.outerjoin(Usuario.papeis).order_by(
            Papel.nome.asc(), Usuario.nome.asc()
        )
        usuarios = self.session.scalars(query)

        return list(usuarios)

    def existe_usuario(self):
        """Metodo para verificar se existe usuarios no banco."""
        query = exists(select(1).select_from(Usuario)).select()
        existe = self.session.scalar(query)
        return existe
