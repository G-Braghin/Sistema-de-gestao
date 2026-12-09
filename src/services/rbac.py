from src.enums import PermissaoCodigo
from src.models import Papel, Permissao
from src.repositories.rbac import RbacRepository


class RbacService:
    def __init__(self, repository: RbacRepository):
        self.repository = repository

    def sincronizar_permissoes(self):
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
                descricao='Tem permissao total ao rescursos do sistema.',
                protegido=True,
            )
            self.repository.criar_papel(admin)

        admin.permissoes = self.repository.listar_permissoes()

        return admin

    def criar_papel(
        self, nome: str, descricao: str, codigos_permissoes: list[str]
    ) -> Papel:
        if self.repository.buscar_papel_nome(nome):
            raise ValueError('Ja existe um papel com este nome.')

        codigos = set(codigos_permissoes)
        permissoes = self.repository.buscar_permissoes_codigos(codigos)

        codi_inavalido = sorted(codigos - {perm.codigo for perm in permissoes})

        if codi_inavalido:
            raise ValueError(f'Permissoes inexistentes: {codi_inavalido}')

        papel = Papel(nome=nome, descricao=descricao, permissoes=permissoes)

        return self.repository.criar_papel(papel)

    def listar_papeis(self) -> list[Papel]:
        papeis = self.repository.listar_papeis()

        return papeis

    def buscar_papel_detalhes(self, papel_id) -> Papel:
        papel = self.repository.buscar_papel_com_permissoes(papel_id)
        if papel is None:
            raise LookupError('Papel nao encontrado no banco.')
        return papel

    def deletar_papel(self, papel_id: str):
        papel = self.repository.buscar_papel_com_permissoes(papel_id)
        self._verificar_papel(papel)

        self.repository.deletar_papel(papel)

    def editar_permissoes(self, papel_id: int, *, permissoes_ids: list[int]) -> Papel:
        papel = self.repository.buscar_papel_com_permissoes(papel_id)
        self._verificar_papel(papel)
        if len(permissoes_ids) != len(set(permissoes_ids)):
            raise ValueError('Existem permissoes duplicadas.')

        permissoes = self.repository.buscar_permissoes_id(permissoes_ids)

        if len(permissoes) != len(set(permissoes_ids)):
            raise LookupError('Uma ou mais permissoes nao foram encontradas.')
        papel.permissoes = permissoes
        return self.repository.editar_papel(papel)

    def editar_info_papel(
        self,
        papel_id: int,
        *,
        nome: str | None = None,
        descricao: str | None = None,
    ) -> Papel:
        if nome is None and descricao is None:
            raise ValueError('Informe ao menos um campo para editar')

        papel = self.repository.buscar_papel_com_permissoes(papel_id)
        self._verificar_papel(papel)
        if nome is not None and nome != papel.nome:
            outro_papel = self.repository.buscar_papel_nome(nome)
            if outro_papel is not None:
                raise ValueError('Ja existe um papel com esse nome.')
            papel.nome = nome
        if descricao is not None:
            papel.descricao = descricao

        return self.repository.editar_papel(papel)

    @staticmethod
    def _verificar_papel(papel: Papel) -> None:
        if papel is None:
            raise LookupError('Papel nao encontrado.')
        if papel.protegido:
            raise PermissionError('Papel protegido pelo sistema.')
