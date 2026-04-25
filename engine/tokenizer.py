import re
from typing import List, Tuple, Any

# Token Types
KEYWORD = 'KEYWORD'
IDENTIFIER = 'IDENTIFIER'
STRING_LITERAL = 'STRING_LITERAL'
NUMBER = 'NUMBER'
OPERATOR = 'OPERATOR'
PUNCTUATION = 'PUNCTUATION'
EOF = 'EOF'

KEYWORDS = {
    'CREATE', 'DATABASE', 'TABLE', 'INSERT', 'INTO', 'VALUES', 
    'SELECT', 'FROM', 'WHERE', 'UPDATE', 'SET', 'DELETE', 
    'JOIN', 'ON', 'AND', 'OR', 'INT', 'VARCHAR', 'TEXT', 'BOOLEAN'
}

# Regex for different token types
TOKEN_REGEX = [
    (r'\s+', None),  # Whitespace
    (r'--.*', None), # Comments
    (r'\'[^\']*\'', STRING_LITERAL), # Single quote strings
    (r'"[^"]*"', STRING_LITERAL), # Double quote strings
    (r'\d+(\.\d+)?', NUMBER), # Numbers
    (r'[a-zA-Z_][a-zA-Z0-9_]*', IDENTIFIER), # Identifiers
    (r'<=|>=|<>|!=|==|=|<|>', OPERATOR), # Operators
    (r'[(),*]', PUNCTUATION) # Punctuation
]

class Token:
    def __init__(self, type: str, value: str):
        self.type = type
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)})"

def tokenize(query: str) -> List[Token]:
    tokens = []
    pos = 0
    length = len(query)

    while pos < length:
        match = None
        for regex, token_type in TOKEN_REGEX:
            pattern = re.compile(regex)
            match = pattern.match(query, pos)
            if match:
                text = match.group(0)
                if token_type:
                    val = text
                    if token_type == STRING_LITERAL:
                        val = text[1:-1] # Remove quotes
                        tokens.append(Token(token_type, val))
                    elif token_type == IDENTIFIER and text.upper() in KEYWORDS:
                        tokens.append(Token(KEYWORD, text.upper()))
                    else:
                        tokens.append(Token(token_type, val))
                pos = match.end(0)
                break
        
        if not match:
            raise ValueError(f"Illegal character at position {pos}: {query[pos]}")
    
    tokens.append(Token(EOF, ''))
    return tokens
