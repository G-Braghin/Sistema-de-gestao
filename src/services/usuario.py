from src.models import Papel, Usuario
from src.repositories.rbac import RbacRepository
from src.repositories.usuario import UsuarioRepository
from src.services.autenticacao import AutenticacaoService
from src.settings import Settings


class UsuarioService:
    def __init__(
        self,
        usuario_repository: UsuarioRepository,
        autenticacao_service: AutenticacaoService,
        rbac_repo: RbacRepository,
    ):
        self.usuario_repository = usuario_repository
        self.autenticacao_service = autenticacao_service
        self.rbac_repo = rbac_repo

    def cadastrar_usuario(
        self,
        usuario_logado: Usuario,
        nome: str,
        senha: str,
        papeis_ids: list[int],
    ) -> Usuario:
        papeis = self._buscar_e_validar_papeis(papeis_ids, usuario_logado)
        novo_user = Usuario(
            nome=nome,
            senha=self.autenticacao_service.gerar_senha_hash(senha),
            papeis=papeis,
        )
        novo_user = self.usuario_repository.criar(novo_user)

        return novo_user

    def resetar_senha(
        self, usuario_logado: Usuario, id_usuario_alvo: int, nova_senha: str
    ) -> Usuario:
        usuario_alvo = self.usuario_repository.buscar_por_id_detalhes(id_usuario_alvo)

        self._verificar_usuario(usuario_alvo, usuario_logado)
        self._verificar_papeis(usuario_logado=usuario_logado, usuario_alvo=usuario_alvo)

        nova_senha_hash = self.autenticacao_service.gerar_senha_hash(nova_senha)
        usuario_alvo.senha = nova_senha_hash
        usuario = self.usuario_repository.atualizar(usuario_alvo)

        return usuario

    def atualizar_senha_usuario(
        self, usuario_logado: Usuario, senha_atual: str, nova_senha: str
    ) -> None:

        if senha_atual == nova_senha:
            raise ValueError('A nova senha nao pode ser igual a atual.')

        usuario = self.usuario_repository.buscar_por_id(usuario_logado.id)

        if not usuario:
            raise LookupError('Usuario nao encontrado ou removido do sistema')

        if not usuario.ativo:
            raise PermissionError('Usuario Desativado.')

        if not self.autenticacao_service.verificar_senha(senha_atual, usuario.senha):
            raise ValueError('Senha atual incorreta.')

        nova_senha_hash = self.autenticacao_service.gerar_senha_hash(nova_senha)
        usuario.senha = nova_senha_hash

        self.usuario_repository.atualizar(usuario)

    def atualizar_status(
        self, usuario_logado: Usuario, id_usuario_alvo: int, status_ativo: bool
    ) -> Usuario:

        usuario_alvo = self.usuario_repository.buscar_por_id_detalhes(id_usuario_alvo)
        self._verificar_usuario(usuario_alvo, usuario_logado)

        self._verificar_papeis(usuario_logado=usuario_logado, usuario_alvo=usuario_alvo)

        if status_ativo == usuario_alvo.ativo:
            raise ValueError(
                f'Usuario ja esta {"ativo." if status_ativo else "desativado."}'
            )
        usuario_alvo.ativo = status_ativo
        usuario = self.usuario_repository.atualizar(usuario_alvo)

        return usuario

    def atribuir_papel(
        self, usuario_logado: Usuario, id_alvo: int, papeis_ids: list[int]
    ) -> Usuario:
        usuario_alvo = self.usuario_repository.buscar_por_id_detalhes(id_alvo)
        self._verificar_usuario(usuario_alvo, usuario_logado)

        papeis = self._buscar_e_validar_papeis(papeis_ids, usuario_logado, usuario_alvo)

        usuario_alvo.papeis = papeis
        return self.usuario_repository.atualizar(usuario_alvo)

    def listar_usuarios(self, status_ativo: bool = True) -> list:
        usuarios = self.usuario_repository.listar(status_ativo)

        return usuarios

    def garantir_admin(self, papel_admin: Papel) -> None | Usuario:
        if self.usuario_repository.existe_usuario_papel(papel_admin.nome):
            return None

        senha_do_ambiente = Settings().SENHA_PADRAO_FABRICA
        senha_hash = self.autenticacao_service.gerar_senha_hash(senha_do_ambiente)
        admin_padrao = Usuario(
            nome='admin', senha=senha_hash, papeis=[papel_admin], protegido=True
        )
        admin = self.usuario_repository.criar(admin_padrao)

        return admin

    @staticmethod
    def _verificar_usuario(
        usuario_alvo: Usuario | None, usuario_logado: Usuario | None = None
    ) -> None:
        if not usuario_alvo:
            raise LookupError('Usuário não encontrado.')
        if usuario_alvo.protegido:
            raise PermissionError('Usuario protegido pelo sistema.')
        if usuario_logado and usuario_logado.id == usuario_alvo.id:
            raise ValueError('Nao e possivel modificar a propria conta.')

    def _buscar_e_validar_papeis(
        self,
        papeis_ids: list[int],
        usuario_logado: Usuario,
        usuario_alvo: Usuario | None = None,
    ) -> list[Papel]:
        if len(papeis_ids) != len(set(papeis_ids)):
            raise ValueError('Existem papeis duplicados.')
        papeis = self.rbac_repo.buscar_papeis_ids(papeis_ids)
        if len(papeis) != len(set(papeis_ids)):
            raise LookupError('Um ou mais papeis informados nao foram encontrados.')

        self._verificar_papeis(usuario_logado, papeis, usuario_alvo)

        return papeis

    @staticmethod
    def _verificar_papeis(
        usuario_logado: Usuario,
        papeis: list[Papel] | None = None,
        usuario_alvo: Usuario | None = None,
    ) -> None:
        if not usuario_logado.papeis:
            raise PermissionError('Usuario logado nao possui papeis atribuidos.')

        maior_nivel_logado = max(papel.nivel for papel in usuario_logado.papeis)

        if usuario_alvo and usuario_alvo.papeis:
            maior_nivel_alvo = max(papel.nivel for papel in usuario_alvo.papeis)
            if maior_nivel_logado <= maior_nivel_alvo:
                raise PermissionError('Sem permissao para alterar papeis deste usuario')

        if papeis:
            maior_nivel_alvo = max(papel.nivel for papel in papeis)
            if maior_nivel_alvo >= maior_nivel_logado:
                raise PermissionError(
                    'Voce nao pode atribuir um papel de nivel igual ou superior ao seu.'
                )
