from pydantic import BaseModel, Field

from src.api.schemas.types import NomeFormatar, SenhaValida


class Token(BaseModel):
    access_token: str
    token_type: str


# Entrada
class UsuarioCadastro(BaseModel):
    nome: NomeFormatar = Field(examples=['Bob'])
    papeis: list[str] | None = Field(default=[])
    senha: SenhaValida


class AtualizarSenha(BaseModel):
    senha_atual: SenhaValida
    nova_senha: SenhaValida


class FiltroListarUsuario(BaseModel):
    ativo: bool = Field(default=True)


class ResetarSenha(BaseModel):
    nova_senha: SenhaValida


# Saida
class PapelPublico(BaseModel):
    nome: str
    descricao: str | None


class UsuarioPublico(BaseModel):
    id: int
    nome: str
    papeis: list[PapelPublico]
    ativo: bool


class UsuarioLista(BaseModel):
    usuarios: list[UsuarioPublico]
