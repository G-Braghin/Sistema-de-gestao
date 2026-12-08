from pydantic import BaseModel, Field

from src.api.schemas.types import NomeFormatar


# Entrada
class PapelCriar(BaseModel):
    nome: NomeFormatar = Field(examples=['Estoquista'])
    descricao: str = Field(min_length=4)
    codigos_permissoes: list[str] | None


# Saida/Resposta
class PermissaoResponse(BaseModel):
    id: int
    codigo: str
    descricao: str | None = None


class PapelResponse(BaseModel):
    id: int
    nome: str
    descricao: str | None


class PapelDetalhes(PapelResponse):
    permissoes: list[PermissaoResponse]
