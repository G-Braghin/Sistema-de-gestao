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

    def __new__(cls, codigo: str, descricao: str):
        obj = str.__new__(cls, codigo)
        obj._value_ = codigo
        obj.descricao = descricao

        return obj

    # Usuarios
    USUARIO_CRIAR = 'usuario:criar', 'Permite cadastrar usuario'
    USUARIO_EDITAR = 'usuario:editar', 'Permite editar informacoes de usuario'
    USUARIO_LISTAR = 'usuario:listar', 'Permite visualizar resumo de usuario'
    USUARIO_VISUALIZAR = 'usuario:visualizar', 'Permite visualizar detalhes de usuario'
    USUARIO_ALTERAR_STATUS = 'usuario:alterar_status', 'Permite Ativa/Desativar usuario'
    EDITAR_PERFIL = 'usuario:editar_perfil', 'Permiter editar o proprio perfil'

    # Papel
    PAPEL_GERENCIAR = 'papel:gerenciar', 'Gerenciar papeis e suas permissoes'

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
