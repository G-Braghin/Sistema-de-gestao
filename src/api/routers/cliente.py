from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import PositiveInt

from src.api.dependencies.seguranca import solicitar_permissao
from src.api.dependencies.services import ClienteServiceDep
from src.api.schemas.cliente import (
    ClienteAtualizar,
    ClienteBuscarCpf,
    ClienteCadastro,
    ClienteDetalhes,
    ClienteListar,
    FiltroClienteListar,
)
from src.api.schemas.common import AtualizarStatus, Mensagem
from src.enums import PermissaoCodigo
from src.models import Cliente

router = APIRouter(prefix='/clientes', tags=['clientes'])


@router.post(
    '',
    response_model=ClienteDetalhes,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_CRIAR.value))],
)
def cadastrar_cliente(dados: ClienteCadastro, service: ClienteServiceDep) -> Cliente:
    cliente = service.cadastrar_cliente(
        dados.nome, dados.cpf, dados.telefone, dados.endereco
    )

    return cliente


@router.get(
    '/cpf',
    response_model=ClienteDetalhes,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_VISUALIZAR.value))
    ],
)
def buscar_info_cliente_por_cpf(
    cpf_cliente: Annotated[ClienteBuscarCpf, Query()],
    service: ClienteServiceDep,
) -> Cliente:
    cliente = service.buscar_cliente_cpf(cpf_cliente.cpf)

    return cliente


@router.get(
    '/{id_cliente}',
    response_model=ClienteDetalhes,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_VISUALIZAR.value))
    ],
)
def buscar_cliente_id(id_cliente: PositiveInt, service: ClienteServiceDep) -> Cliente:
    cliente = service.buscar_cliente_id(id_cliente)

    return cliente


@router.patch(
    '/{id_cliente}',
    response_model=ClienteDetalhes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_EDITAR.value))],
)
def atualizar_cliente(
    id_cliente: PositiveInt,
    dados: ClienteAtualizar,
    service: ClienteServiceDep,
) -> Cliente:

    cliente = service.atualizar(
        id_cliente,
        nome=dados.nome,
        endereco=dados.endereco,
        telefone=dados.telefone,
    )

    return cliente


@router.patch(
    '/{id_cliente}/status',
    response_model=Mensagem,
    dependencies=[
        Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_ALTERAR_STATUS.value))
    ],
)
def mudar_status_cliente(
    id_cliente: PositiveInt,
    status: AtualizarStatus,
    service: ClienteServiceDep,
) -> dict[str, str]:

    cliente = service.atualizar_status(id_cliente, status.ativo)
    status = 'ativado' if cliente.ativo else 'desativado'

    return {'mensagem': f'Cliente {cliente.nome} {status} com sucesso.'}


@router.get(
    '',
    response_model=ClienteListar,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_LISTAR.value))],
)
def listar_clientes(
    filtro: Annotated[FiltroClienteListar, Query()],
    service: ClienteServiceDep,
) -> dict[str, list[Cliente]]:
    clientes = service.listar(filtro.ativo)

    return {'clientes': clientes}
