from pydantic import BaseModel, Field

from src.api.schemas.types import NomeFormatar


class PapelCriar(BaseModel):
    nome: NomeFormatar = Field(examples=['Estoquista'])
    descricao: str = Field(min_length=4)
    codigos_permissoes: list[str] | None


class PapelResponse(BaseModel):
    nome: str
    descricao: str
