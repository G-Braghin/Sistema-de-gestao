class SistemaErro(Exception):
    """Execao base do sistema."""


class NotFoundError(SistemaErro):
    """Rescurso nao encontrado."""


class ConflictError(SistemaErro):
    """Conflito com estado atual do recurso."""


class PermissionDeniedError(SistemaErro):
    """Operacao nao permitida."""


class BusinessRuleError(SistemaErro):
    """Regra de negocio violada."""


class AuthenticationError(SistemaErro):
    """Falha na autenticacao do usuario."""


class ValidationError(SistemaErro):
    """Dados invalidos para a operacao."""


class ConfigurationError(SistemaErro):
    """Configuracoes invalidas ou ausentes na aplicacao."""
