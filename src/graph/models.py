from pydantic import BaseModel

class FailedTest(BaseModel):
    test_name: str
    error_message: str
    stack_trace: str
    line_number: int