from src.core.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ConfigurationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from src.models import Papel, Usuario
from src.repositories.rbac import RbacRepository
from src.repositories.usuario import UsuarioRepository
from src.services.autenticacao import AutenticacaoService
from src.services.hierarquia import HierarquiaService
from src.settings import Settings


class UsuarioService:
    def __init__(
        self,
        usuario_repository: UsuarioRepository,
        autenticacao_service: AutenticacaoService,
        rbac_repo: RbacRepository,
        hierarquia: HierarquiaService,
    ):
        self.usuario_repository = usuario_repository
        self.autenticacao_service = autenticacao_service
        self.rbac_repo = rbac_repo
        self.hierarquia = hierarquia

    def cadastrar_usuario(
        self,
        usuario_logado: Usuario,
        nome: str,
        senha: str,
        papeis_ids: list[int],
    ) -> Usuario:
        papeis = self._buscar_papeis(papeis_ids)
        self.hierarquia.verificar_atribuicao_papeis(usuario_logado, papeis)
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
        usuario_alvo = self._obter_usuario(id_usuario_alvo)

        self._verificar_pode_modificar(usuario_alvo, usuario_logado)
        self.hierarquia.verificar_hierarquia_usuario(
            usuario_logado=usuario_logado, usuario_alvo=usuario_alvo
        )

        nova_senha_hash = self.autenticacao_service.gerar_senha_hash(nova_senha)
        usuario_alvo.senha = nova_senha_hash
        usuario = self.usuario_repository.atualizar(usuario_alvo)

        return usuario

    def atualizar_senha_usuario(
        self, usuario_logado: Usuario, senha_atual: str, nova_senha: str
    ) -> None:
        if not self.autenticacao_service.verificar_senha(
            senha_atual, usuario_logado.senha
        ):
            raise AuthenticationError('Senha atual incorreta.')
        if senha_atual == nova_senha:
            raise ValidationError('A nova senha nao pode ser igual a atual.')

        nova_senha_hash = self.autenticacao_service.gerar_senha_hash(nova_senha)
        usuario_logado.senha = nova_senha_hash

        self.usuario_repository.atualizar(usuario_logado)

    def atualizar_status(
        self, usuario_logado: Usuario, id_usuario_alvo: int, status_ativo: bool
    ) -> Usuario:
        usuario_alvo = self._obter_usuario(id_usuario_alvo)

        self._verificar_pode_modificar(usuario_alvo, usuario_logado)
        self.hierarquia.verificar_hierarquia_usuario(
            usuario_logado=usuario_logado, usuario_alvo=usuario_alvo
        )

        if status_ativo == usuario_alvo.ativo:
            raise ConflictError(
                f'Usuario ja esta {"ativo." if status_ativo else "desativado."}'
            )

        usuario_alvo.ativo = status_ativo
        usuario = self.usuario_repository.atualizar(usuario_alvo)

        return usuario

    def atribuir_papel(
        self, usuario_logado: Usuario, id_alvo: int, papeis_ids: list[int]
    ) -> Usuario:
        usuario_alvo = self._obter_usuario(id_alvo)

        self._verificar_pode_modificar(usuario_alvo, usuario_logado)
        self.hierarquia.verificar_hierarquia_usuario(usuario_logado, usuario_alvo)

        papeis = self._buscar_papeis(papeis_ids)

        self.hierarquia.verificar_atribuicao_papeis(usuario_logado, papeis)
        usuario_alvo.papeis = papeis

        return self.usuario_repository.atualizar(usuario_alvo)

    def listar_usuarios(
        self, usuario_logado: Usuario, status_ativo: bool = True
    ) -> list[Usuario]:
        usuarios = self.usuario_repository.listar(status_ativo)

        return self.hierarquia.filtrar_usuarios_visiveis(usuario_logado, usuarios)

    def buscar_usuario_detalhes(self, usuario_logado: Usuario, id_alvo: int) -> Usuario:
        usuario_alvo = self._obter_usuario(id_alvo)

        if usuario_logado.id != usuario_alvo.id:
            self.hierarquia.verificar_hierarquia_usuario(usuario_logado, usuario_alvo)

        return usuario_alvo

    def _obter_usuario(self, id_usuario: int) -> Usuario:
        usuario = self.usuario_repository.buscar_por_id_detalhes(id_usuario)
        if not usuario:
            raise NotFoundError('Usuário não encontrado.')

        return usuario

    @staticmethod
    def _verificar_pode_modificar(
        usuario_alvo: Usuario, usuario_logado: Usuario
    ) -> None:
        if usuario_alvo.protegido:
            raise BusinessRuleError('Usuario protegido pelo sistema.')
        if usuario_logado.id == usuario_alvo.id:
            raise BusinessRuleError('Nao e possivel modificar a propria conta.')

    def _buscar_papeis(self, papeis_ids: list[int]) -> list[Papel]:
        if len(papeis_ids) != len(set(papeis_ids)):
            raise ValidationError('Existem papeis duplicados.')

        papeis = self.rbac_repo.buscar_papeis_ids(papeis_ids)

        if len(papeis) != len(set(papeis_ids)):
            raise NotFoundError('Um ou mais papeis informados nao foram encontrados.')

        return papeis

    def garantir_admin(self, papel_admin: Papel) -> Usuario | None:
        if self.usuario_repository.existe_usuario_papel(papel_admin.nome):
            return None

        settings = Settings()
        if not settings.SENHA_ADMIN or not settings.SENHA_ADMIN.strip():
            raise ConfigurationError('SENHA_ADMIN nao configurada no .env')

        senha_hash = self.autenticacao_service.gerar_senha_hash(settings.SENHA_ADMIN)
        admin_padrao = Usuario(
            nome=Settings().NOME_ADMIN,
            senha=senha_hash,
            papeis=[papel_admin],
            protegido=True,
        )

        admin = self.usuario_repository.criar(admin_padrao)

        return admin
