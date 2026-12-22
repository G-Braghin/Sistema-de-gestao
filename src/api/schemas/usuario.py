from pydantic import BaseModel, Field, PositiveInt

from src.api.schemas.rbac import PapelResponse, PapelResumo
from src.api.schemas.types import NomeFormatar, SenhaValida


class Token(BaseModel):
    access_token: str
    token_type: str


# Entrada
class UsuarioCadastro(BaseModel):
    nome: NomeFormatar = Field(examples=['Bob'])
    senha: SenhaValida
    papeis_ids: list[PositiveInt] | None = Field(default=[])


class AtualizarSenha(BaseModel):
    senha_atual: SenhaValida
    nova_senha: SenhaValida


class FiltroListarUsuario(BaseModel):
    ativo: bool = Field(default=True)


class ResetarSenha(BaseModel):
    nova_senha: SenhaValida


# Saida
class UsuarioPublico(BaseModel):
    id: int
    nome: str
    papeis: list[PapelResumo]


class UsuarioDetalhes(BaseModel):
    id: int
    nome: str
    papeis: list[PapelResponse]
    ativo: bool


class UsuarioLista(BaseModel):
    usuarios: list[UsuarioPublico]


class UsuarioAtualizarPapel(BaseModel):
    papeis_ids: list[PositiveInt]


class UsuarioPerfil(BaseModel):
    id: int
    nome: str
    papeis: list[PapelResponse]
    permissoes: list[str]
