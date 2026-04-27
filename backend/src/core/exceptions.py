class AppError(Exception):
    """业务异常：携带 HTTP 语义状态码与对外 message。"""

    def __init__(self, message: str, code: int = 400):
        self.message = message
        self.code = code
        super().__init__(message)
