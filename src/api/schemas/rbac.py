from pydantic import BaseModel, Field, PositiveInt

from src.api.schemas.types import NivelHierarquia, NomeFormatar


# Entrada
class PapelCriar(BaseModel):
    nome: NomeFormatar = Field(examples=['Estoquista'])
    descricao: str | None = Field(min_length=4, default=None)
    permissoes_ids: list[PositiveInt] | None
    nivel: NivelHierarquia


class PapelAtualizarInfo(BaseModel):
    nome: NomeFormatar | None = Field(examples=['Estoquista'], default=None)
    descricao: str | None = Field(min_length=4, default=None)
    nivel: NivelHierarquia | None = None


class EditarPermissoes(BaseModel):
    permissoes_ids: list[PositiveInt]


# Saida/Resposta
class PermissaoResponse(BaseModel):
    id: int
    codigo: str
    descricao: str | None = None


class PapelResumo(BaseModel):
    id: int
    nome: str


class PapelResponse(PapelResumo):
    descricao: str | None = None
    nivel: int


class PapelDetalhes(PapelResponse):
    permissoes: list[PermissaoResponse]


class PermissaoListar(BaseModel):
    permissoes: list[PermissaoResponse]


class PapelListar(BaseModel):
    papeis: list[PapelResponse]
