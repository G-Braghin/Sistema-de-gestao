import re

from src.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from src.models import Cliente
from src.repositories.cliente import ClienteRepository

CLIENTE_NAO_ATIVO = 'Cliente esta desativado.'
CLIENTE_NAO_ENCONTRADO = 'Cliente nao encontrado.'


class ClienteService:
    def __init__(self, cliente_repository: ClienteRepository):
        self.cliente_repository = cliente_repository

    def buscar_cliente_cpf(self, cpf_cliente) -> Cliente:
        cliente = self.cliente_repository.buscar_por_cpf(cpf_cliente)
        self._verificar_cliente_existe(cliente)

        return cliente

    def buscar_cliente_id(self, id_cliente: int) -> Cliente:
        cliente = self.cliente_repository.buscar_por_id(id_cliente)
        self._verificar_cliente_existe(cliente)

        return cliente

    def cadastrar_cliente(
        self, nome: str, cpf: str, telefone: str, endereco: str | None = None
    ) -> Cliente:
        cpf = re.sub(r'\D', '', cpf)

        cliente_existente = self.cliente_repository.buscar_por_cpf(cpf)
        if cliente_existente:
            raise ConflictError('O CPF já está cadastrado.')

        novo_cliente = Cliente(
            nome=nome.strip(),
            cpf=cpf,
            telefone=telefone,
            endereco=endereco.strip() if endereco is not None else None,
        )
        cliente_criado = self.cliente_repository.criar(novo_cliente)

        return cliente_criado

    def atualizar(
        self,
        id_cliente: int,
        *,
        nome: str | None = None,
        telefone: str | None = None,
        endereco: str | None = None,
    ) -> Cliente:
        cliente = self._buscar_cliente_ativo(id_cliente)

        if nome is not None:
            cliente.nome = nome.strip()

        if telefone is not None:
            telefone = re.sub(r'\D', '', telefone)

            cliente.telefone = telefone

        if endereco is not None:
            cliente.endereco = endereco.strip()

        return self.cliente_repository.atualizar(cliente)

    def listar(self, status_ativo: bool = True) -> list[Cliente]:
        return self.cliente_repository.listar(status_ativo)

    def atualizar_status(self, id_cliente: int, status_ativo: bool) -> Cliente:
        cliente = self.cliente_repository.buscar_por_id(id_cliente)

        if cliente is None:
            raise NotFoundError(CLIENTE_NAO_ENCONTRADO)

        if cliente.ativo == status_ativo:
            raise BusinessRuleError(
                'Cliente ja esta ativo.'
                if status_ativo
                else 'Cliente ja esta desativado.'
            )
        cliente.ativo = status_ativo
        cliente_atualizado = self.cliente_repository.atualizar(cliente)

        return cliente_atualizado

    def _buscar_cliente_ativo(self, id_cliente: int) -> Cliente:
        cliente = self.cliente_repository.buscar_por_id(id_cliente)
        self._verificar_cliente_ativo(cliente)

        return cliente

    @staticmethod
    def _verificar_cliente_existe(cliente) -> None:
        if cliente is None:
            raise NotFoundError(CLIENTE_NAO_ENCONTRADO)

    @classmethod
    def _verificar_cliente_ativo(cls, cliente) -> None:
        cls._verificar_cliente_existe(cliente)
        if not cliente.ativo:
            raise BusinessRuleError(CLIENTE_NAO_ATIVO)
