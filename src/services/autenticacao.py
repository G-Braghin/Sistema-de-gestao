from pwdlib import PasswordHash

from src.core.exceptions import AuthenticationError, PermissionDeniedError
from src.repositories.usuario import UsuarioRepository


class AutenticacaoService:
    password_hash = PasswordHash.recommended()

    def __init__(self, usuario_repository: UsuarioRepository):
        self.usuario_repository = usuario_repository

    @staticmethod
    def gerar_senha_hash(senha: str):
        return AutenticacaoService.password_hash.hash(senha)

    @staticmethod
    def verificar_senha(senha: str, senha_hash: str):
        return AutenticacaoService.password_hash.verify(senha, senha_hash)

    def autenticar(self, id_usuario: int, senha: str):

        usuario = self.usuario_repository.buscar_por_id(id_usuario)
        if not usuario or not self.verificar_senha(senha, usuario.senha):
            raise AuthenticationError('ID ou Senha Invalidos.')

        if not usuario.ativo:
            raise PermissionDeniedError('Usuário inativo.')

        return usuario
