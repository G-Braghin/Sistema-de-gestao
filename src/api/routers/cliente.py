from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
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
    '/cadastro',
    response_model=ClienteDetalhes,
    status_code=HTTPStatus.CREATED,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_CRIAR.value))],
)
def cadastrar_cliente(dados: ClienteCadastro, service: ClienteServiceDep) -> Cliente:
    try:
        cliente = service.cadastrar_cliente(
            dados.nome, dados.cpf, dados.telefone, dados.endereco
        )
        return cliente
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro


@router.post(
    '/buscar',
    response_model=ClienteDetalhes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_VISUALIZAR))],
)
def buscar_info_cliente_por_cpf(
    cpf_cliente: ClienteBuscarCpf,
    service: ClienteServiceDep,
) -> Cliente:
    try:
        cliente = service.buscar_cliente_cpf(cpf_cliente.cpf)
        return cliente
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro


@router.patch(
    '/{id_cliente}/atualizar-info',
    response_model=ClienteDetalhes,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_EDITAR))],
)
def atualizar_cliente(
    id_cliente: PositiveInt,
    dados: ClienteAtualizar,
    service: ClienteServiceDep,
) -> Cliente:
    try:
        cliente = service.atualizar(
            id_cliente,
            nome=dados.nome,
            endereco=dados.endereco,
            telefone=dados.telefone,
        )
        return cliente
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro


@router.patch(
    '/{id_cliente}/status',
    response_model=Mensagem,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_ALTERAR_STATUS))],
)
def mudar_status_cliente(
    id_cliente: PositiveInt,
    status: AtualizarStatus,
    service: ClienteServiceDep,
) -> dict[str, str]:
    try:
        cliente = service.atualizar_status(id_cliente, status.ativo)
        status = 'ativado' if cliente.ativo else 'desativado'
        return {'mensagem': f'Cliente {cliente.nome} {status} com sucesso.'}
    except ValueError as erro:
        raise HTTPException(
            status_code=HTTPStatus.UNPROCESSABLE_CONTENT, detail=str(erro)
        ) from erro
    except LookupError as erro:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=str(erro)
        ) from erro


@router.get(
    '/listar',
    response_model=ClienteListar,
    dependencies=[Depends(solicitar_permissao(PermissaoCodigo.CLIENTE_LISTAR))],
)
def listar_clientes(
    filtro: Annotated[FiltroClienteListar, Query()],
    service: ClienteServiceDep,
) -> dict[str, list[Cliente]]:
    clientes = service.listar(filtro.ativo)
    return {'clientes': clientes}
