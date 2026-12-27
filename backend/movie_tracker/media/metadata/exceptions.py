class MetadataBaseException(Exception):
    """Metadata Base Exception"""


class MetadataUnknownException(MetadataBaseException):
    """Metadata Unknown Exception"""


class MetadataNotFoundException(MetadataBaseException):
    """Metadata Not Found Exception"""


class MetadataParseException(MetadataBaseException):
    """Metadata Parse Exception"""


class MetadataTimeoutException(MetadataBaseException):
    """Metadata Timeout Exception"""


class MetadataRateLimitException(MetadataBaseException):
    """Metadata Rate Limit Exception"""


class MetadataResponseException(MetadataBaseException):
    """Metadata Response Exception"""
