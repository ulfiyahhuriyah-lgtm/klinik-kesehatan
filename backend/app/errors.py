class ApiError(Exception):
    """Kesalahan yang diubah menjadi respons JSON seragam:
    {"error": {"code": "...", "message": "..."}}
    """

    def __init__(self, status: int, code: str, message: str, details=None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.details = details
