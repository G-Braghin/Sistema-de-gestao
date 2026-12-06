from sqlalchemy import exists, select
from sqlalchemy.orm import Session, selectinload

from src.models import Papel, Usuario


class UsuarioRepository:
    def __init__(self, session: Session):
        self.session = session

    def buscar_por_id_detalhes(self, id_usuario: int) -> Usuario | None:
        """Metodo para buscar informacoes de papeis e permissoes de usuario no banco."""
        query = (
            select(Usuario)
            .where(Usuario.id == id_usuario)
            .options(selectinload(Usuario.papeis).selectinload(Papel.permissoes))
        )
        usuario = self.session.scalar(query)
        return usuario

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

    def existe_usuario_papel(self, nome_papel) -> bool:
        """Metodo para verificar se existe usuarios com determinado papel no banco."""
        query = select(
            exists(
                select(1)
                .select_from(Usuario)
                .join(Usuario.papeis)
                .where(Papel.nome == nome_papel)
            )
        )
        existe = bool(self.session.scalar(query))

        return existe
