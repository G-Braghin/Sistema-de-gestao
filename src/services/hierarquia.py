from src.core.exceptions import PermissionDeniedError
from src.models import Papel, Permissao, Usuario


class HierarquiaService:
    @staticmethod
    def _obter_maior_nivel(usuario: Usuario) -> int:
        if not usuario.papeis:
            raise PermissionDeniedError('Usuário nao possui papeis atribuídos.')

        return max(papel.nivel for papel in usuario.papeis)

    @classmethod
    def verificar_hierarquia_usuario(
        cls,
        usuario_logado: Usuario,
        usuario_alvo: Usuario,
    ) -> None:
        """Verifica a hierarquia entre o usuário logado e usuário alvo."""
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        if not usuario_alvo.papeis:
            return

        nivel_alvo = cls._obter_maior_nivel(usuario_alvo)

        if nivel_logado <= nivel_alvo:
            raise PermissionDeniedError('Sem permissão para gerenciar este usuário.')

    @classmethod
    def verificar_hierarquia_papel(cls, usuario_logado: Usuario, papel: Papel) -> None:
        """Verificar a hierarquia entre usuário logado e papel."""
        nivel_usuario = cls._obter_maior_nivel(usuario_logado)

        if nivel_usuario <= papel.nivel:
            raise PermissionDeniedError(
                'Sem permissão para gerenciar um papel '
                'de nível igual ou superior ao seu.'
            )

    @classmethod
    def verificar_atribuicao_papeis(
        cls,
        usuario_logado: Usuario,
        papeis: list[Papel],
    ) -> None:
        """Verificar se usuário logado tem permissão para atribuir papeis."""
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        if not papeis:
            return

        maior_nivel_atribuido = max(papel.nivel for papel in papeis)

        if maior_nivel_atribuido >= nivel_logado:
            raise PermissionDeniedError(
                'Sem permissão para atribuir um papel '
                'de nível igual ou superior ao seu.'
            )

    @classmethod
    def verificar_criacao_papel(
        cls,
        usuario_logado: Usuario,
        nivel: int,
    ) -> None:
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        if nivel >= nivel_logado:
            raise PermissionDeniedError(
                'Sem permissão para criar um papel de nível igual ou superior ao seu.'
            )

    @classmethod
    def verificar_edicao_nivel_papel(
        cls,
        usuario_logado: Usuario,
        papel: Papel,
        novo_nivel: int,
    ) -> None:
        """Verifica se usuário logado pode editar o papel selecionado."""
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        if papel.nivel >= nivel_logado:
            raise PermissionDeniedError(
                'Sem permissão para editar um papel de nível igual ou superior ao seu.'
            )

        if novo_nivel >= nivel_logado:
            raise PermissionDeniedError(
                'O novo nível nao pode ser igual ou superior ao seu.'
            )

    @classmethod
    def verificar_permissoes_delegaveis(
        cls, usuario_logado: Usuario, permissoes: list[Permissao]
    ) -> None:
        """Verifica se usuário logado pode delegar as permissões
        com base no que ele possui."""
        permissoes_usuario = {
            permissao.codigo
            for papel in usuario_logado.papeis
            for permissao in papel.permissoes
        }

        permissoes_invalidos = {
            permissao.codigo
            for permissao in permissoes
            if permissao.codigo not in permissoes_usuario
        }

        if permissoes_invalidos:
            raise PermissionDeniedError(
                'Sem permissão para delegar estas permissões:'
                f' {sorted(permissoes_invalidos)}'
            )

    @classmethod
    def filtrar_papeis_visiveis(
        cls, usuario_logado: Usuario, papeis: list[Papel]
    ) -> list[Papel]:
        """Filtra papeis visíveis com base no maior nível do usuário."""
        nivel = cls._obter_maior_nivel(usuario_logado)

        return [papel for papel in papeis if papel.nivel < nivel]

    @classmethod
    def filtrar_usuarios_visiveis(
        cls, usuario_logado: Usuario, usuarios: list[Usuario]
    ) -> list[Usuario]:
        """Filtra usuários visíveis com base no maior nível do usuário."""
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        return [
            usuario
            for usuario in usuarios
            if not usuario.papeis or cls._obter_maior_nivel(usuario) < nivel_logado
        ]

    @classmethod
    def filtrar_permissoes_visiveis(
        cls, usuario_logado: Usuario, permissoes: list[Permissao]
    ) -> list[Permissao]:
        """Filtra as permissões que o usuário pode
        visualizar com base nas que já possui."""

        codigos_usuario = {
            perm.codigo for papel in usuario_logado.papeis for perm in papel.permissoes
        }

        return [perm for perm in permissoes if perm.codigo in codigos_usuario]
