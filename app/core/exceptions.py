class AppException(Exception):
    """Base class for all application exceptions."""

    status_code = 500
    error_code = "APPLICATION_ERROR"

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


# ==========================================
# RESOURCE EXCEPTIONS
# ==========================================

class NotFoundException(AppException):
    status_code = 404
    error_code = "RESOURCE_NOT_FOUND"

    def __init__(self, resource: str, resource_id: object):
        super().__init__(
            f"{resource} with id {resource_id} was not found"
        )


class AlreadyExistsException(AppException):
    status_code = 409
    error_code = "RESOURCE_ALREADY_EXISTS"

    def __init__(self, resource: str):
        super().__init__(f"{resource} already exists")


class ResourceConflictException(AppException):
    status_code = 409
    error_code = "RESOURCE_CONFLICT"


# ==========================================
# BUSINESS EXCEPTIONS
# ==========================================

class BusinessRuleException(AppException):
    status_code = 422
    error_code = "BUSINESS_RULE_VIOLATION"


class InvalidStateTransitionException(AppException):
    status_code = 422
    error_code = "INVALID_STATE_TRANSITION"


# ==========================================
# SECURITY EXCEPTIONS
# ==========================================

class AuthenticationException(AppException):
    status_code = 401
    error_code = "AUTHENTICATION_REQUIRED"


class PermissionDeniedException(AppException):
    status_code = 403
    error_code = "PERMISSION_DENIED"


# ==========================================
# DATABASE EXCEPTIONS
# ==========================================

class DatabaseOperationException(AppException):
    status_code = 500
    error_code = "DATABASE_OPERATION_FAILED"


class DatabaseConnectionException(AppException):
    status_code = 503
    error_code = "DATABASE_CONNECTION_FAILED"


# ==========================================
# EXTERNAL SERVICE EXCEPTIONS
# ==========================================

class ExternalServiceException(AppException):
    status_code = 502
    error_code = "EXTERNAL_SERVICE_ERROR"


class ServiceUnavailableException(AppException):
    status_code = 503
    error_code = "SERVICE_UNAVAILABLE"


# ==========================================
# FILE EXCEPTIONS
# ==========================================

class FileOperationException(AppException):
    status_code = 500
    error_code = "FILE_OPERATION_FAILED"


class FileNotFoundException(AppException):
    status_code = 404
    error_code = "FILE_NOT_FOUND"


class InvalidFileException(AppException):
    status_code = 422
    error_code = "INVALID_FILE"
