import json
import hashlib
import traceback
import inspect
from dataclasses import dataclass, asdict, field
from typing import Any, Dict

@dataclass
class ScrapperExceptionMessage:
    message: str
    stacktrace: str
    exception_type: str
    file_path: str
    method_name: str
    parameters: Dict[str, Any]
    dedupe_key: str = field(init=False)

    def __post_init__(self):
        # Normalize stack trace: remove line numbers and memory addresses to group similar errors
        # Example: "File "foo.py", line 123, in bar" -> "File "foo.py", in bar"
        # and "at 0x12345678" -> ""
        import re
        normalized_stack_trace = re.sub(r', line \d+', '', self.stacktrace)
        normalized_stack_trace = re.sub(r' at 0x[0-9a-fA-F]+', '', normalized_stack_trace)
        
        # Normalize parameters: sort keys and ensure string representation
        try:
            normalized_params = json.dumps(self.parameters, sort_keys=True, default=str)
        except Exception:
            normalized_params = str(self.parameters)
        
        raw_key = f"{self.file_path}:{self.method_name}:{self.exception_type}:{normalized_stack_trace}:{normalized_params}"
        self.dedupe_key = hashlib.sha256(raw_key.encode('utf-8')).hexdigest()

    def to_json(self):
        return json.dumps(asdict(self))

def create_exception_message(e: Exception) -> ScrapperExceptionMessage:
    tb = e.__traceback__
    while tb.tb_next:
        tb = tb.tb_next
    frame = tb.tb_frame
    
    file_path = frame.f_code.co_filename
    method_name = frame.f_code.co_name
    
    arg_info = inspect.getargvalues(frame)
    parameters = {arg: arg_info.locals[arg] for arg in arg_info.args}
    if arg_info.varargs:
        parameters[arg_info.varargs] = arg_info.locals[arg_info.varargs]
    if arg_info.keywords:
        parameters[arg_info.keywords] = arg_info.locals[arg_info.keywords]
        
    safe_params = {}
    for k, v in parameters.items():
        try:
            json.dumps(v)
            safe_params[k] = v
        except (TypeError, OverflowError):
            safe_params[k] = str(v)

    return ScrapperExceptionMessage(
        message=str(e),
        stacktrace=traceback.format_exc(),
        exception_type=type(e).__name__,
        file_path=file_path,
        method_name=method_name,
        parameters=safe_params
    )
