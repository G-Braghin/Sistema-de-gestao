from sqlalchemy.orm import Session

from src.database.database import get_session
from src.repositories.rbac import RbacRepository
from src.repositories.usuario import UsuarioRepository
from src.services.autenticacao import AutenticacaoService
from src.services.hierarquia import HierarquiaService
from src.services.rbac import RbacService
from src.services.usuario import UsuarioService


def inicializar_sistema(session: Session):
    hierarquia = HierarquiaService()
    rbac_repository = RbacRepository(session)
    rbac_service = RbacService(rbac_repository, hierarquia)
    usuario_repo = UsuarioRepository(session)
    autenticacao_serv = AutenticacaoService(usuario_repo)
    usuario_serv = UsuarioService(
        usuario_repo, autenticacao_serv, rbac_repository, hierarquia
    )

    resumo = rbac_service.sincronizar_permissoes()
    papel_admin = rbac_service.garantir_papel_admin()

    admin = usuario_serv.garantir_admin(papel_admin)

    print(resumo)

    if admin:
        print('Administrador padrão criado com sucesso!')
    else:
        print('Já existem administrador cadastrado. Nenhuma alteração realizada.')


def main():
    with get_session() as session:
        inicializar_sistema(session)


if __name__ == '__main__':
    main()
