from pydantic import BaseModel

class GeneratedTest(BaseModel):

    function_name: str
    function_id: str
    module_name: str
    class_name: str | None = None
    source_file: str
    generated_test_file:str
    test_code: str
    # file_name: str
    # framework: str
    # generation_status: str

class TestGenerationContext(BaseModel):
    language: str
    framework: str
    module_name: str
    class_name: str | None
    import_path: str
    function_name: str
    source_code: str
