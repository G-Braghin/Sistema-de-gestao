from src.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from src.enums import PermissaoCodigo
from src.models import Papel, Permissao, Usuario
from src.repositories.rbac import RbacRepository
from src.services.hierarquia import HierarquiaService


class RbacService:
    def __init__(self, repository: RbacRepository, hierarquia: HierarquiaService):
        self.repository = repository
        self.hierarquia = hierarquia

    def criar_papel(
        self,
        usuario_logado: Usuario,
        nome: str,
        descricao: str,
        nivel: int,
        permissoes_ids: list[int],
    ) -> Papel:
        if self.repository.buscar_papel_nome(nome):
            raise ConflictError('Ja existe um papel com este nome.')

        self.hierarquia.verificar_criacao_papel(usuario_logado, nivel)

        permissoes = self._buscar_verificar_permissoes(permissoes_ids)
        self.hierarquia.verificar_permissoes_delegaveis(usuario_logado, permissoes)

        papel = Papel(
            nome=nome, descricao=descricao, nivel=nivel, permissoes=permissoes
        )

        return self.repository.criar_papel(papel)

    def listar_papeis(self, usuario_logado: Usuario) -> list[Papel]:
        papeis = self.repository.listar_papeis()

        return self.hierarquia.filtrar_papeis_visiveis(usuario_logado, papeis)

    def buscar_papel_detalhes(self, usuario_logado: Usuario, papel_id: int) -> Papel:
        papel = self.repository.buscar_papel_com_permissoes(papel_id)

        if papel is None:
            raise NotFoundError('Papel nao encontrado no banco.')
        self.hierarquia.verificar_hierarquia_papel(usuario_logado, papel)

        return papel

    def deletar_papel(self, usuario_logado: Usuario, papel_id: int):
        papel = self._buscar_e_verificar_papel(usuario_logado, papel_id)
        if self.repository.existe_usuarios_papel(papel):
            raise BusinessRuleError(
                'Nao e possível excluir um papel que esta associado a usuários.'
            )
        self.repository.deletar_papel(papel)

    def editar_permissoes(
        self,
        usuario_logado: Usuario,
        papel_id: int,
        *,
        permissoes_ids: list[int],
    ) -> Papel:
        papel = self._buscar_e_verificar_papel(usuario_logado, papel_id)

        permissoes = self._buscar_verificar_permissoes(permissoes_ids)
        self.hierarquia.verificar_permissoes_delegaveis(usuario_logado, permissoes)

        papel.permissoes = permissoes
        return self.repository.editar_papel(papel)

    def editar_info_papel(
        self,
        usuario_logado: Usuario,
        papel_id: int,
        *,
        nome: str | None = None,
        descricao: str | None = None,
        nivel: int | None = None,
    ) -> Papel:
        if nome is None and descricao is None and nivel is None:
            raise BusinessRuleError('Informe ao menos um campo para editar')

        papel = self._buscar_e_verificar_papel(usuario_logado, papel_id)

        if nivel is not None:
            self.hierarquia.verificar_edicao_nivel_papel(usuario_logado, papel, nivel)
            papel.nivel = nivel
        if nome is not None and nome != papel.nome:
            outro_papel = self.repository.buscar_papel_nome(nome)
            if outro_papel is not None:
                raise ConflictError('Ja existe um papel com esse nome.')
            papel.nome = nome

        if descricao is not None:
            papel.descricao = descricao

        return self.repository.editar_papel(papel)

    def listar_permissoes(self, usuario_logado: Usuario) -> list[Permissao]:
        permissoes = self.repository.listar_permissoes()

        return self.hierarquia.filtrar_permissoes_visiveis(usuario_logado, permissoes)

    @staticmethod
    def _verificar_papel(papel: Papel) -> None:
        if papel is None:
            raise NotFoundError('Papel nao encontrado.')
        if papel.protegido:
            raise BusinessRuleError('Papel protegido pelo sistema.')

    def _buscar_verificar_permissoes(
        self, permissoes_ids: list[int]
    ) -> list[Permissao]:
        if len(permissoes_ids) != len(set(permissoes_ids)):
            raise ValidationError('Existem permissões duplicadas.')

        permissoes = self.repository.buscar_permissoes_id(permissoes_ids)

        if len(permissoes) != len(set(permissoes_ids)):
            raise NotFoundError('Uma ou mais permissões nao foram encontradas.')

        return permissoes

    def _buscar_e_verificar_papel(
        self,
        usuario_logado: Usuario,
        papel_id: int,
    ) -> Papel:
        papel = self.repository.buscar_papel_com_permissoes(papel_id)

        self._verificar_papel(papel)
        self.hierarquia.verificar_hierarquia_papel(usuario_logado, papel)

        return papel

    # Sincronizacao e criacao de papel admin

    def sincronizar_permissoes(self) -> dict[str, int]:
        permissoes_sistema = {perm.value: perm.descricao for perm in PermissaoCodigo}
        permissoes_banco = {
            perm.codigo: perm for perm in self.repository.listar_permissoes()
        }

        permissoes_add = []
        permissoes_del = []
        atualizadas = 0

        for codigo, descricao in permissoes_sistema.items():
            existe_banco = permissoes_banco.get(codigo)
            if existe_banco is None:
                permissoes_add.append(Permissao(codigo=codigo, descricao=descricao))
            elif existe_banco.descricao != descricao:
                existe_banco.descricao = descricao
                atualizadas += 1

        for codigo, permissao in permissoes_banco.items():
            if codigo not in permissoes_sistema:
                permissoes_del.append(permissao)

        if permissoes_add:
            self.repository.adicionar_permissoes(permissoes_add)
        if permissoes_del:
            self.repository.deletar_permissoes(permissoes_del)

        return {
            'adicionadas': len(permissoes_add),
            'atualizadas': atualizadas,
            'removidas': len(permissoes_del),
        }

    def garantir_papel_admin(self) -> Papel:
        admin = self.repository.buscar_papel_nome('Administrador')
        if not admin:
            admin = Papel(
                nome='Administrador',
                descricao='Tem permissão total aos recursos do sistema.',
                nivel=100,
                protegido=True,
            )
            self.repository.criar_papel(admin)

        admin.permissoes = self.repository.listar_permissoes()

        return admin
