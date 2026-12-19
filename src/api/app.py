from fastapi import FastAPI

from src.api.exception_handlers import registrar_handlers
from src.api.routers import (
    autenticacao,
    cliente,
    estoque,
    gerenciamento_usuarios,
    produto,
    rbac,
    relatorio,
    usuarios,
    venda,
)

app = FastAPI(title='Sistema de Gestao')
registrar_handlers(app)

app.include_router(autenticacao.router)
app.include_router(usuarios.router)
app.include_router(gerenciamento_usuarios.router)
app.include_router(cliente.router)
app.include_router(produto.router)
app.include_router(estoque.router)
app.include_router(venda.router)
app.include_router(relatorio.router)
app.include_router(rbac.router)
