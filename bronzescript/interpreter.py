import random
from dataclasses import dataclass
from typing import Any, List, Optional


class InterpreterError(Exception):
    pass


TokenType = str

TOKEN_EOF = "EOF"
TOKEN_IDENT = "IDENT"
TOKEN_STRING = "STRING"
TOKEN_NUMBER = "NUMBER"
TOKEN_LBRACKET = "LBRACKET"
TOKEN_RBRACKET = "RBRACKET"
TOKEN_LPAREN = "LPAREN"
TOKEN_RPAREN = "RPAREN"
TOKEN_GT = "GT"
TOKEN_DOT = "DOT"
TOKEN_COMMA = "COMMA"
TOKEN_SEMICOLON = "SEMICOLON"
TOKEN_EQUAL = "EQUAL"
TOKEN_LOCAL = "LOCAL"

KEYWORDS = {
    "local": TOKEN_LOCAL,
}


@dataclass
class Token:
    type: TokenType
    text: str
    literal: Any
    position: int


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.start = 0
        self.current = 0
        self.tokens: List[Token] = []

    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.start = self.current
            self.scan_token()
        self.tokens.append(Token(TOKEN_EOF, "", None, self.current))
        return self.tokens

    def is_at_end(self) -> bool:
        return self.current >= len(self.source)

    def scan_token(self) -> None:
        char = self.advance()
        if char.isspace():
            return
        if char.isalpha() or char == "_":
            self.identifier()
            return
        if char == '"':
            self.string()
            return
        if char.isdigit():
            self.number()
            return
        if char == "[":
            self.add_token(TOKEN_LBRACKET)
            return
        if char == "]":
            self.add_token(TOKEN_RBRACKET)
            return
        if char == "(":
            self.add_token(TOKEN_LPAREN)
            return
        if char == ")":
            self.add_token(TOKEN_RPAREN)
            return
        if char == ">":
            self.add_token(TOKEN_GT)
            return
        if char == ".":
            self.add_token(TOKEN_DOT)
            return
        if char == ",":
            self.add_token(TOKEN_COMMA)
            return
        if char == ";":
            self.add_token(TOKEN_SEMICOLON)
            return
        if char == "=":
            self.add_token(TOKEN_EQUAL)
            return
        raise InterpreterError(f"Invalid character at position {self.current - 1}: '{char}'")

    def advance(self) -> str:
        char = self.source[self.current]
        self.current += 1
        return char

    def add_token(self, type_: TokenType, literal: Any = None) -> None:
        text = self.source[self.start:self.current]
        self.tokens.append(Token(type_, text, literal, self.start))

    def peek(self) -> str:
        if self.is_at_end():
            return "\0"
        return self.source[self.current]

    def identifier(self) -> None:
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        text = self.source[self.start:self.current]
        token_type = KEYWORDS.get(text, TOKEN_IDENT)
        self.add_token(token_type, text)

    def string(self) -> None:
        value = []
        while not self.is_at_end() and self.peek() != '"':
            value.append(self.advance())
        if self.is_at_end():
            raise InterpreterError("Unterminated string literal")
        self.advance()
        literal = "".join(value)
        self.add_token(TOKEN_STRING, literal)

    def number(self) -> None:
        while self.peek().isdigit():
            self.advance()
        text = self.source[self.start:self.current]
        self.add_token(TOKEN_NUMBER, int(text))


@dataclass
class Expr:
    pass


@dataclass
class StringLiteral(Expr):
    value: str


@dataclass
class NumberLiteral(Expr):
    value: int


@dataclass
class VariableExpr(Expr):
    name: str


@dataclass
class ListLiteral(Expr):
    items: List[Expr]


@dataclass
class GroupingExpr(Expr):
    expression: Expr


@dataclass
class Statement:
    pass


@dataclass
class Assignment(Statement):
    name: str
    value: Expr
    local: bool = False


@dataclass
class PrintStatement(Statement):
    modifiers: List[str]
    arguments: List[Expr]


class Parser:
    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.current = 0

    def parse(self) -> List[Statement]:
        statements: List[Statement] = []
        while not self.is_at_end():
            if self.check(TOKEN_EOF):
                break
            statements.append(self.statement())
        return statements

    def statement(self) -> Statement:
        if self.match(TOKEN_LOCAL):
            return self.assignment(local=True)
        if self.check(TOKEN_IDENT) and self.peek().text == "printmsg":
            return self.print_statement()
        if self.check(TOKEN_IDENT) and self.peek_next().type == TOKEN_EQUAL:
            return self.assignment(local=False)
        raise InterpreterError(f"Unexpected token: {self.peek().text}")

    def assignment(self, local: bool) -> Assignment:
        if local:
            self.consume(TOKEN_LOCAL, "Expected variable name after 'local'.")
        name_token = self.consume(TOKEN_IDENT, "Expected variable name.")
        self.consume(TOKEN_EQUAL, "Expected '=' after variable name.")
        value = self.expression()
        return Assignment(name_token.literal, value, local=local)

    def print_statement(self) -> PrintStatement:
        self.consume(TOKEN_IDENT, "Expected 'printmsg'.")
        modifiers: List[str] = []
        while self.match(TOKEN_DOT):
            modifier = self.consume(TOKEN_IDENT, "Expected modifier after '.'.")
            modifiers.append(modifier.literal)
        self.consume(TOKEN_GT, "Expected '>' after printmsg.")
        self.consume(TOKEN_LPAREN, "Expected '(' after '>'.")
        arguments = self.expression_list()
        self.consume(TOKEN_RPAREN, "Expected ')' after print arguments.")
        return PrintStatement(modifiers, arguments)

    def expression_list(self) -> List[Expr]:
        items: List[Expr] = []
        if self.check(TOKEN_RPAREN):
            return items
        items.append(self.expression())
        while self.match(TOKEN_SEMICOLON):
            items.append(self.expression())
        return items

    def expression(self) -> Expr:
        if self.match(TOKEN_STRING):
            return StringLiteral(self.previous().literal)
        if self.match(TOKEN_NUMBER):
            return NumberLiteral(self.previous().literal)
        if self.match(TOKEN_IDENT):
            return VariableExpr(self.previous().literal)
        if self.match(TOKEN_LBRACKET):
            items: List[Expr] = []
            if not self.check(TOKEN_RBRACKET):
                items.append(self.expression())
                while self.match(TOKEN_COMMA):
                    items.append(self.expression())
            self.consume(TOKEN_RBRACKET, "Expected ']' after list literal.")
            return ListLiteral(items)
        if self.match(TOKEN_LPAREN):
            expression = self.expression()
            self.consume(TOKEN_RPAREN, "Expected ')' after expression.")
            return GroupingExpr(expression)
        raise InterpreterError(f"Unexpected expression token: {self.peek().text}")

    def match(self, *token_types: TokenType) -> bool:
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def consume(self, token_type: TokenType, message: str) -> Token:
        if self.check(token_type):
            return self.advance()
        raise InterpreterError(f"{message} Found '{self.peek().text}'.")

    def check(self, token_type: TokenType) -> bool:
        if self.is_at_end():
            return False
        return self.peek().type == token_type

    def advance(self) -> Token:
        if not self.is_at_end():
            self.current += 1
        return self.previous()

    def peek(self) -> Token:
        return self.tokens[self.current]

    def peek_next(self) -> Token:
        if self.current + 1 >= len(self.tokens):
            return Token(TOKEN_EOF, "", None, self.current + 1)
        return self.tokens[self.current + 1]

    def previous(self) -> Token:
        return self.tokens[self.current - 1]

    def is_at_end(self) -> bool:
        return self.peek().type == TOKEN_EOF


class Environment:
    def __init__(self) -> None:
        self.values: dict[str, Any] = {}

    def define(self, name: str, value: Any) -> None:
        self.values[name] = value

    def get(self, name: str) -> Any:
        if name not in self.values:
            raise InterpreterError(f"Undefined variable '{name}'.")
        return self.values[name]


class BronzeScriptInterpreter:
    def __init__(self) -> None:
        self.environment = Environment()

    def run(self, source: str) -> None:
        tokens = Lexer(source).scan_tokens()
        statements = Parser(tokens).parse()
        for statement in statements:
            self.execute(statement)

    def execute(self, statement: Statement) -> None:
        if isinstance(statement, Assignment):
            value = self.evaluate(statement.value)
            self.environment.define(statement.name, value)
            return
        if isinstance(statement, PrintStatement):
            self.execute_print(statement)
            return
        raise InterpreterError(f"Unknown statement type: {type(statement).__name__}")

    def execute_print(self, statement: PrintStatement) -> None:
        values = [self.evaluate(arg) for arg in statement.arguments]
        if "random" in statement.modifiers and "rand" in statement.modifiers:
            if len(values) != 1:
                raise InterpreterError("random.rand printing expects a single list argument.")
            item = values[0]
            if not isinstance(item, list):
                raise InterpreterError("random.rand requires a list value.")
            print(random.choice(item))
            return

        printed: List[str] = []
        for value in values:
            if isinstance(value, list):
                printed.extend(str(item) for item in value)
            else:
                printed.append(str(value))
        print(" ".join(printed))

    def evaluate(self, expression: Expr) -> Any:
        if isinstance(expression, StringLiteral):
            return expression.value
        if isinstance(expression, NumberLiteral):
            return expression.value
        if isinstance(expression, VariableExpr):
            try:
                return self.environment.get(expression.name)
            except InterpreterError:
                return expression.name
        if isinstance(expression, ListLiteral):
            return [self.evaluate(item) for item in expression.items]
        if isinstance(expression, GroupingExpr):
            return self.evaluate(expression.expression)
        raise InterpreterError(f"Unsupported expression type: {type(expression).__name__}")
