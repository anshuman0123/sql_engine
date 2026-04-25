from typing import List, Dict, Any
from .tokenizer import Token, KEYWORD, IDENTIFIER, STRING_LITERAL, NUMBER, OPERATOR, PUNCTUATION, EOF

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def current_token(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(EOF, '')

    def consume(self) -> Token:
        token = self.current_token()
        self.pos += 1
        return token

    def match_keyword(self, keyword: str) -> bool:
        token = self.current_token()
        if token.type == KEYWORD and token.value == keyword:
            self.consume()
            return True
        return False

    def expect_keyword(self, keyword: str):
        if not self.match_keyword(keyword):
            raise ValueError(f"Expected keyword {keyword}, found {self.current_token().value}")

    def expect_identifier(self) -> str:
        token = self.consume()
        if token.type != IDENTIFIER:
            raise ValueError(f"Expected identifier, found {token.type} ({token.value})")
        return token.value

    def match_punctuation(self, punc: str) -> bool:
        token = self.current_token()
        if token.type == PUNCTUATION and token.value == punc:
            self.consume()
            return True
        return False

    def expect_punctuation(self, punc: str):
        if not self.match_punctuation(punc):
            raise ValueError(f"Expected punctuation '{punc}', found {self.current_token().value}")

    def parse(self) -> Dict[str, Any]:
        token = self.current_token()
        if token.type == KEYWORD:
            if token.value == 'CREATE':
                return self.parse_create()
            elif token.value == 'INSERT':
                return self.parse_insert()
            elif token.value == 'SELECT':
                return self.parse_select()
            elif token.value == 'UPDATE':
                return self.parse_update()
            elif token.value == 'DELETE':
                return self.parse_delete()
        
        raise ValueError(f"Unsupported statement starting with {token.value}")

    def parse_create(self) -> Dict[str, Any]:
        self.expect_keyword('CREATE')
        if self.match_keyword('DATABASE'):
            db_name = self.expect_identifier()
            return {"type": "CREATE_DATABASE", "name": db_name}
        elif self.match_keyword('TABLE'):
            table_name = self.expect_identifier()
            self.expect_punctuation('(')
            columns = []
            while not self.match_punctuation(')'):
                col_name = self.expect_identifier()
                token = self.consume()
                if token.type not in (KEYWORD, IDENTIFIER):
                    raise ValueError(f"Expected column type, found {token.value}")
                col_type = token.value
                columns.append({"name": col_name, "type": col_type})
                self.match_punctuation(',')
            return {"type": "CREATE_TABLE", "name": table_name, "columns": columns}
        raise ValueError("Unsupported CREATE statement")

    def parse_insert(self) -> Dict[str, Any]:
        self.expect_keyword('INSERT')
        self.expect_keyword('INTO')
        table_name = self.expect_identifier()
        self.expect_keyword('VALUES')
        self.expect_punctuation('(')
        values = []
        while not self.match_punctuation(')'):
            token = self.consume()
            if token.type in (STRING_LITERAL, NUMBER, IDENTIFIER):
                val = token.value
                if token.type == NUMBER:
                    val = float(val) if '.' in val else int(val)
                values.append(val)
            else:
                raise ValueError(f"Expected value, found {token.type}")
            self.match_punctuation(',')
        print({"type": "INSERT", "table": table_name, "values": values})
        return {"type": "INSERT", "table": table_name, "values": values}

    def parse_select(self) -> Dict[str, Any]:
        self.expect_keyword('SELECT')
        columns = []
        if self.match_punctuation('*'):
            columns.append('*')
        else:
            while True:
                columns.append(self.expect_identifier())
                if not self.match_punctuation(','):
                    break
        
        self.expect_keyword('FROM')
        table_name = self.expect_identifier()
        
        ast = {"type": "SELECT", "table": table_name, "columns": columns}
        
        if self.match_keyword('WHERE'):
            ast['where'] = self.parse_condition()
            
        return ast

    def parse_condition(self) -> Dict[str, Any]:
        left = self.consume()
        if left.type not in (IDENTIFIER, STRING_LITERAL, NUMBER):
            raise ValueError(f"Expected identifier or literal in condition, found {left.value}")
        
        op = self.consume()
        if op.type != OPERATOR:
            raise ValueError(f"Expected operator in condition, found {op.value}")
            
        right = self.consume()
        if right.type not in (IDENTIFIER, STRING_LITERAL, NUMBER):
            raise ValueError(f"Expected identifier or literal in condition, found {right.value}")
            
        r_val = right.value
        if right.type == NUMBER:
            r_val = float(r_val) if '.' in r_val else int(r_val)
            
        return {"left": left.value, "operator": op.value, "right": r_val}

    def parse_update(self) -> Dict[str, Any]:
        self.expect_keyword('UPDATE')
        table_name = self.expect_identifier()
        self.expect_keyword('SET')
        
        col_name = self.expect_identifier()
        op = self.consume()
        if op.type != OPERATOR or op.value != '=':
            raise ValueError(f"Expected '=' in SET clause, found {op.value}")
            
        val_token = self.consume()
        val = val_token.value
        if val_token.type == NUMBER:
            val = float(val) if '.' in val else int(val)
            
        ast = {"type": "UPDATE", "table": table_name, "set": {"column": col_name, "value": val}}
        if self.match_keyword('WHERE'):
            ast['where'] = self.parse_condition()
        return ast

    def parse_delete(self) -> Dict[str, Any]:
        self.expect_keyword('DELETE')
        self.expect_keyword('FROM')
        table_name = self.expect_identifier()
        ast = {"type": "DELETE", "table": table_name}
        if self.match_keyword('WHERE'):
            ast['where'] = self.parse_condition()
        return ast
