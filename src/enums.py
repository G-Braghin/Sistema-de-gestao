from enum import StrEnum


class PapelEnum(StrEnum):
    ADMIN = 'Administrador'
    GERENTE = 'Gerente'
    FUNCIONARIO = 'Funcionario'


class TipoMovimentacao(StrEnum):
    ENTRADA = 'Entrada'
    SAIDA = 'Saida'


class MotivoMovimentacao(StrEnum):
    VENDA = 'Venda'
    CANCELAMENTO_VENDA = 'CANC. VDA'
    REPOSICAO = 'Reposicao'
    AJUSTE = 'Ajuste'


class StatusVenda(StrEnum):
    CONCLUIDA = 'Concluida'
    CANCELADA = 'Cancelada'


class PermissaoCodigo(StrEnum):
    """Codigos de permissoes do sistemas"""

    def __new__(cls, codigo: str, descricao: str, apenas_admin: bool = False):
        obj = str.__new__(cls, codigo)
        obj._value_ = codigo
        obj.descricao = descricao
        obj.apenas_admin = apenas_admin

        return obj

    # Papel
    PAPEL_LISTAR = 'papel:listar', 'Permite listar papeis que estao no sistema'
    PAPEL_VISUALIZAR = (
        'papel:visualizar',
        'Permite ver as permissoes de papeis do sistema',
    )
    PAPEL_ATRIBUIR = 'papel:atribuir', 'Permite editar papeis de usuarios'
    # Permissao de admin
    PAPEL_GERENCIAR = 'papel:gerenciar', 'Gerenciar papeis e suas permissoes', True

    # Usuarios
    USUARIO_CRIAR = 'usuario:criar', 'Permite cadastrar usuarios'
    USUARIO_LISTAR = 'usuario:listar', 'Permite visualizar resumo de usuarios'
    USUARIO_VISUALIZAR = 'usuario:visualizar', 'Permite visualizar detalhes de usuarios'
    USUARIO_RESETAR_SENHA = 'usuario:resetar_senha', 'Permite resetar senha de usuarios'
    USUARIO_ALTERAR_STATUS = (
        'usuario:alterar_status',
        'Permite ativa/desativar usuarios',
    )

    # Clientes
    CLIENTE_CRIAR = 'cliente:criar', 'Permite cadastrar clientes'
    CLIENTE_EDITAR = 'cliente:editar', 'Permite editar informacoes de clientes'
    CLIENTE_LISTAR = 'cliente:listar', 'Permite visualizar resumo de clientes'
    CLIENTE_VISUALIZAR = 'cliente:visualizar', 'Permite visualizar detalhes de clientes'
    CLIENTE_ALTERAR_STATUS = 'cliente:alterar_status', 'Ativar/Desativar clientes'

    # Produtos
    PRODUTO_CRIAR = 'produto:criar', 'Permite registrar novos produtos'
    PRODUTO_EDITAR = 'produto:editar', 'Permite editar informacoes de produtos'
    PRODUTO_LISTAR = 'produto:listar', 'Permite visualizar informacoes de produtos'

    # Estoque/ Movimentacao
    ESTOQUE_AJUSTAR = 'estoque:ajustar', 'Permite ajustar estoque de produtos'
    MOVIMENTACAO_LISTAR = 'movimentacao:listar', 'Permite visualizar movimentacoes'

    # Venda
    VENDA_CRIAR = 'venda:criar', 'Permite realizar venda'
    VENDA_CANCELAR = 'venda:cancelar', 'Permite cancelar venda'
    VENDA_LISTAR = 'venda:listar', 'Permite visualizar resumos de vendas'
    VENDA_VISUALIZAR = 'venda:visualizar', 'Permite visualizar detalhe de vendas'

    # Relatorio
    RELATORIO_LISTAR = 'relatorio:listar', 'Permite visualizar relatorios'
    RELATORIO_EXPORTAR = 'relatorio:exportar', 'Permite exportar relatorios'
