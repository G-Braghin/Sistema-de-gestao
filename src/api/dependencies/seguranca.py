from http import HTTPStatus
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError, decode

from src.api.dependencies.repositories import UsuarioRepositoryDep
from src.enums import PermissaoCodigo
from src.models import Usuario
from src.settings import Settings

oauth2_schema = OAuth2PasswordBearer(tokenUrl='autenticacao/login')
settings = Settings()


def usuario_atual(
    repository: UsuarioRepositoryDep, token: str = Depends(oauth2_schema)
):

    credentials_exception = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED,
        detail='Nao foi possivel validar as credenciais',
        headers={'WWW-Authenticate': 'Bearer'},
    )
    try:
        payload = decode(token, settings.SECRET_KEY, algorithms=settings.ALGORITHM)
        id_usuario = payload.get('sub')

        if not isinstance(id_usuario, str) or not id_usuario.isdigit():
            raise credentials_exception
    except InvalidTokenError as erro:
        raise credentials_exception from erro
    usuario = repository.buscar_por_id_detalhes(int(id_usuario))
    if not usuario or not usuario.ativo:
        raise credentials_exception
    return usuario


UsuarioLogado = Annotated[Usuario, Depends(usuario_atual)]


def solicitar_permissao(codigo: PermissaoCodigo):
    def checar_permissoes(usuario_logado: UsuarioLogado):
        permissoes = {
            perm.codigo
            for papeis in usuario_logado.papeis
            for perm in papeis.permissoes
        }
        if codigo not in permissoes:
            raise HTTPException(
                status_code=HTTPStatus.FORBIDDEN, detail='Operacao nao permitida.'
            )
        return usuario_logado

    return checar_permissoes
