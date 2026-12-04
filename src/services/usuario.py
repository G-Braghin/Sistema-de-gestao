from src.models import Papel, Usuario
from src.repositories.usuario import UsuarioRepository
from src.services.autenticacao import AutenticacaoService
from src.settings import Settings


class UsuarioService:
    def __init__(
        self,
        usuario_repository: UsuarioRepository,
        autenticacao_service: AutenticacaoService,
    ):
        self.usuario_repository = usuario_repository
        self.autenticacao_service = autenticacao_service

    def cadastrar_usuario(
        self,
        dados_cadastro: Usuario,
    ) -> Usuario:

        novo_user = dados_cadastro
        novo_user.senha = self.autenticacao_service.gerar_senha_hash(
            dados_cadastro.senha
        )
        novo_user = self.usuario_repository.criar(novo_user)

        return novo_user

    def resetar_senha(self, id_usuario_alvo: int, nova_senha: str) -> Usuario:

        usuario_alvo = self.usuario_repository.buscar_por_id(id_usuario_alvo)
        if not usuario_alvo:
            raise LookupError(f'Usuário com id {id_usuario_alvo} não encontrado.')

        if usuario_alvo.protegido:
            raise PermissionError('Usuario protegido pelo sistema.')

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

        usuario_alvo = self.usuario_repository.buscar_por_id(id_usuario_alvo)
        if not usuario_alvo:
            raise LookupError(f'Usuário com id {id_usuario_alvo} não encontrado.')

        if usuario_alvo.protegido:
            raise PermissionError('Usuario protegido pelo sistema.')

        if not status_ativo and usuario_logado.id == usuario_alvo.id:
            raise ValueError('Voce não pode desativar a própria conta.')

        if status_ativo == usuario_alvo.ativo:
            raise ValueError(
                f'Usuario ja esta {"ativo." if status_ativo else "desativado."}'
            )
        usuario_alvo.ativo = status_ativo
        usuario = self.usuario_repository.atualizar(usuario_alvo)

        return usuario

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
