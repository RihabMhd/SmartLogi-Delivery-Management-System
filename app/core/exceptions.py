class SDMSException(Exception):
    """Base exception for SmartLogi Delivery Management System."""

    status_code = 500

    def __init__(self, message: str = "Internal error"):
        self.message = message
        super().__init__(message)


class NotFoundException(SDMSException):
    status_code = 404

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message)


class ConflictException(SDMSException):
    status_code = 409

    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message)


class ForbiddenException(SDMSException):
    status_code = 403

    def __init__(self, message: str = "Access denied"):
        super().__init__(message)


class BusinessRuleException(SDMSException):
    status_code = 422

    def __init__(self, message: str = "Business rule violated"):
        super().__init__(message)