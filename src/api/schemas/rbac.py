from pydantic import BaseModel, Field, PositiveInt

from src.api.schemas.types import NomeFormatar


# Entrada
class PapelCriar(BaseModel):
    nome: NomeFormatar = Field(examples=['Estoquista'])
    descricao: str | None = Field(min_length=4, default=None)
    codigos_permissoes: list[str] | None


class PapelAtualizarInfo(BaseModel):
    nome: NomeFormatar | None = Field(examples=['Estoquista'], default=None)
    descricao: str | None = Field(min_length=4, default=None)


class EditarPermissoes(BaseModel):
    permissoes_ids: list[PositiveInt]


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
