from src.models import Papel, Usuario


class HierarquiaService:
    @staticmethod
    def _obter_maior_nivel(usuario: Usuario) -> int:
        if not usuario.papeis:
            raise PermissionError('Usuario nao possui papeis atribuidos.')

        return max(papel.nivel for papel in usuario.papeis)

    @classmethod
    def verificar_hierarquia_usuario(
        cls,
        usuario_logado: Usuario,
        usuario_alvo: Usuario,
    ) -> None:
        """Verifica a hierarquia entre o usuario_logado e usuario alvo."""
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        if not usuario_alvo.papeis:
            return

        nivel_alvo = cls._obter_maior_nivel(usuario_alvo)

        if nivel_logado <= nivel_alvo:
            raise PermissionError('Sem permissao para gerenciar este usuario.')

    @classmethod
    def verificar_atribuicao_papeis(
        cls,
        usuario_logado: Usuario,
        papeis: list[Papel],
    ) -> None:
        """Verificar se usuario logado tem permissao para atribuir papeis."""
        nivel_logado = cls._obter_maior_nivel(usuario_logado)

        if not papeis:
            return

        maior_nivel_atribuido = max(papel.nivel for papel in papeis)

        if maior_nivel_atribuido >= nivel_logado:
            raise PermissionError(
                'Voce nao pode atribuir um papel de nivel igual ou superior ao seu.'
            )
