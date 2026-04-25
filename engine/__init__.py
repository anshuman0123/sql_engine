from .tokenizer import tokenize
from .parser import Parser
from .executor import Executor

def execute_query(query: str, current_db: str = "default"):
    tokens = tokenize(query)
    print(tokens)
    parser = Parser(tokens)
    ast = parser.parse()
    executor = Executor(current_db)
    return executor.execute(ast)
