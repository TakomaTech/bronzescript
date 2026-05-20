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
TOKEN_PLUS = "PLUS"
TOKEN_MINUS = "MINUS"
TOKEN_STAR = "STAR"
TOKEN_SLASH = "SLASH"
TOKEN_PERCENT = "PERCENT"
TOKEN_BANG = "BANG"
TOKEN_BANG_EQUAL = "BANG_EQUAL"
TOKEN_EQUAL_EQUAL = "EQUAL_EQUAL"
TOKEN_LESS = "LESS"
TOKEN_LESS_EQUAL = "LESS_EQUAL"
TOKEN_GREATER_EQUAL = "GREATER_EQUAL"
TOKEN_ARROW = "ARROW"
TOKEN_LOCAL = "LOCAL"
TOKEN_IF = "IF"
TOKEN_ELSE = "ELSE"
TOKEN_WHILE = "WHILE"
TOKEN_AND = "AND"
TOKEN_OR = "OR"
TOKEN_NOT = "NOT"
TOKEN_TRUE = "TRUE"
TOKEN_FALSE = "FALSE"

KEYWORDS = {
    "local": TOKEN_LOCAL,
    "if": TOKEN_IF,
    "else": TOKEN_ELSE,
    "while": TOKEN_WHILE,
    "and": TOKEN_AND,
    "or": TOKEN_OR,
    "not": TOKEN_NOT,
    "true": TOKEN_TRUE,
    "false": TOKEN_FALSE,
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
            self.add_token(TOKEN_GREATER_EQUAL if self.match("=") else TOKEN_GT)
            return
        if char == "<":
            self.add_token(TOKEN_LESS_EQUAL if self.match("=") else TOKEN_LESS)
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
        if char == "+":
            self.add_token(TOKEN_PLUS)
            return
        if char == "-":
            if self.match(">"):
                self.add_token(TOKEN_ARROW)
            else:
                self.add_token(TOKEN_MINUS)
            return
        if char == "*":
            self.add_token(TOKEN_STAR)
            return
        if char == "/":
            self.add_token(TOKEN_SLASH)
            return
        if char == "%":
            self.add_token(TOKEN_PERCENT)
            return
        if char == "!":
            self.add_token(TOKEN_BANG_EQUAL if self.match("=") else TOKEN_BANG)
            return
        if char == "=":
            self.add_token(TOKEN_EQUAL_EQUAL if self.match("=") else TOKEN_EQUAL)
            return
        raise InterpreterError(f"Invalid character at position {self.current - 1}: '{char}'")

    def advance(self) -> str:
        char = self.source[self.current]
        self.current += 1
        return char

    def add_token(self, type_: TokenType, literal: Any = None) -> None:
        text = self.source[self.start:self.current]
        self.tokens.append(Token(type_, text, literal, self.start))

    def match(self, expected: str) -> bool:
        if self.is_at_end():
            return False
        if self.source[self.current] != expected:
            return False
        self.current += 1
        return True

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
class BoolLiteral(Expr):
    value: bool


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
class UnaryExpr(Expr):
    operator: str
    right: Expr


@dataclass
class BinaryExpr(Expr):
    left: Expr
    operator: str
    right: Expr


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


@dataclass
class IfStatement(Statement):
    condition: Expr
    then_branch: List[Statement]
    else_branch: Optional[List[Statement]] = None


@dataclass
class WhileStatement(Statement):
    condition: Expr
    body: List[Statement]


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
        if self.match(TOKEN_IF):
            return self.if_statement()
        if self.match(TOKEN_WHILE):
            return self.while_statement()
        if self.check(TOKEN_IDENT) and self.peek().text == "printmsg":
            return self.print_statement()
        if self.check(TOKEN_IDENT) and self.peek_next().type == TOKEN_EQUAL:
            return self.assignment(local=False)
        raise InterpreterError(f"Unexpected token: {self.peek().text}")

    def assignment(self, local: bool) -> Assignment:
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

    def if_statement(self) -> IfStatement:
        condition = self.expression()
        self.consume(TOKEN_ARROW, "Expected '->' after if condition.")
        self.consume(TOKEN_LPAREN, "Expected '(' after '->'.")
        then_branch = self.block()
        self.consume(TOKEN_RPAREN, "Expected ')' after if block.")
        else_branch: Optional[List[Statement]] = None
        if self.match(TOKEN_ELSE):
            self.consume(TOKEN_ARROW, "Expected '->' after else.")
            self.consume(TOKEN_LPAREN, "Expected '(' after '->'.")
            else_branch = self.block()
            self.consume(TOKEN_RPAREN, "Expected ')' after else block.")
        return IfStatement(condition, then_branch, else_branch)

    def while_statement(self) -> WhileStatement:
        condition = self.expression()
        self.consume(TOKEN_ARROW, "Expected '->' after while condition.")
        self.consume(TOKEN_LPAREN, "Expected '(' after '->'.")
        body = self.block()
        self.consume(TOKEN_RPAREN, "Expected ')' after while block.")
        return WhileStatement(condition, body)

    def block(self) -> List[Statement]:
        statements: List[Statement] = []
        while not self.check(TOKEN_RPAREN) and not self.is_at_end():
            statements.append(self.statement())
        return statements

    def expression_list(self) -> List[Expr]:
        items: List[Expr] = []
        if self.check(TOKEN_RPAREN):
            return items
        items.append(self.expression())
        while self.match(TOKEN_SEMICOLON):
            items.append(self.expression())
        return items

    def expression(self) -> Expr:
        return self.or_expression()

    def or_expression(self) -> Expr:
        expression = self.and_expression()
        while self.match(TOKEN_OR):
            operator = self.previous().text
            right = self.and_expression()
            expression = BinaryExpr(expression, operator, right)
        return expression

    def and_expression(self) -> Expr:
        expression = self.equality()
        while self.match(TOKEN_AND):
            operator = self.previous().text
            right = self.equality()
            expression = BinaryExpr(expression, operator, right)
        return expression

    def equality(self) -> Expr:
        expression = self.comparison()
        while self.match(TOKEN_EQUAL_EQUAL, TOKEN_BANG_EQUAL):
            operator = self.previous().text
            right = self.comparison()
            expression = BinaryExpr(expression, operator, right)
        return expression

    def comparison(self) -> Expr:
        expression = self.term()
        while self.match(TOKEN_GT, TOKEN_GREATER_EQUAL, TOKEN_LESS, TOKEN_LESS_EQUAL):
            operator = self.previous().text
            right = self.term()
            expression = BinaryExpr(expression, operator, right)
        return expression

    def term(self) -> Expr:
        expression = self.factor()
        while self.match(TOKEN_PLUS, TOKEN_MINUS):
            operator = self.previous().text
            right = self.factor()
            expression = BinaryExpr(expression, operator, right)
        return expression

    def factor(self) -> Expr:
        expression = self.unary()
        while self.match(TOKEN_STAR, TOKEN_SLASH, TOKEN_PERCENT):
            operator = self.previous().text
            right = self.unary()
            expression = BinaryExpr(expression, operator, right)
        return expression

    def unary(self) -> Expr:
        if self.match(TOKEN_BANG, TOKEN_NOT, TOKEN_MINUS):
            operator = self.previous().text
            right = self.unary()
            return UnaryExpr(operator, right)
        return self.primary()

    def primary(self) -> Expr:
        if self.match(TOKEN_STRING):
            return StringLiteral(self.previous().literal)
        if self.match(TOKEN_NUMBER):
            return NumberLiteral(self.previous().literal)
        if self.match(TOKEN_TRUE):
            return BoolLiteral(True)
        if self.match(TOKEN_FALSE):
            return BoolLiteral(False)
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
        if isinstance(statement, IfStatement):
            if self.is_truthy(self.evaluate(statement.condition)):
                self.execute_block(statement.then_branch)
            elif statement.else_branch is not None:
                self.execute_block(statement.else_branch)
            return
        if isinstance(statement, WhileStatement):
            while self.is_truthy(self.evaluate(statement.condition)):
                self.execute_block(statement.body)
            return
        raise InterpreterError(f"Unknown statement type: {type(statement).__name__}")

    def execute_block(self, statements: List[Statement]) -> None:
        for statement in statements:
            self.execute(statement)

    def execute_print(self, statement: PrintStatement) -> None:
        values: List[Any] = []
        for arg in statement.arguments:
            try:
                values.append(self.evaluate(arg))
            except InterpreterError:
                if isinstance(arg, VariableExpr):
                    values.append(arg.name)
                else:
                    raise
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
        if isinstance(expression, BoolLiteral):
            return expression.value
        if isinstance(expression, VariableExpr):
            return self.environment.get(expression.name)
        if isinstance(expression, ListLiteral):
            return [self.evaluate(item) for item in expression.items]
        if isinstance(expression, GroupingExpr):
            return self.evaluate(expression.expression)
        if isinstance(expression, UnaryExpr):
            right = self.evaluate(expression.right)
            return self.evaluate_unary(expression.operator, right)
        if isinstance(expression, BinaryExpr):
            left = self.evaluate(expression.left)
            right = self.evaluate(expression.right)
            return self.evaluate_binary(left, expression.operator, right)
        raise InterpreterError(f"Unsupported expression type: {type(expression).__name__}")

    def evaluate_unary(self, operator: str, right: Any) -> Any:
        if operator in ("!", "not"):
            return not self.is_truthy(right)
        if operator == "-":
            if not isinstance(right, int):
                raise InterpreterError("Unary '-' requires a number.")
            return -right
        raise InterpreterError(f"Unsupported unary operator: {operator}")

    def evaluate_binary(self, left: Any, operator: str, right: Any) -> Any:
        if operator == "+":
            if isinstance(left, int) and isinstance(right, int):
                return left + right
            return str(left) + str(right)
        if operator == "-":
            if isinstance(left, int) and isinstance(right, int):
                return left - right
            raise InterpreterError("'-' requires two numbers.")
        if operator == "*":
            if isinstance(left, int) and isinstance(right, int):
                return left * right
            raise InterpreterError("'*' requires two numbers.")
        if operator == "/":
            if isinstance(left, int) and isinstance(right, int):
                if right == 0:
                    raise InterpreterError("Division by zero.")
                return left // right
            raise InterpreterError("'/' requires two numbers.")
        if operator == "%":
            if isinstance(left, int) and isinstance(right, int):
                if right == 0:
                    raise InterpreterError("Modulo by zero.")
                return left % right
            raise InterpreterError("'%' requires two numbers.")
        if operator in ("==", "!="):
            if operator == "==":
                return left == right
            return left != right
        if operator in (">", "<", ">=", "<="):
            if not (isinstance(left, int) and isinstance(right, int)) and not (
                isinstance(left, str) and isinstance(right, str)
            ):
                raise InterpreterError(f"'{operator}' requires numbers or strings.")
            if operator == ">":
                return left > right
            if operator == "<":
                return left < right
            if operator == ">=":
                return left >= right
            return left <= right
        if operator == "and":
            return self.is_truthy(left) and self.is_truthy(right)
        if operator == "or":
            return self.is_truthy(left) or self.is_truthy(right)
        raise InterpreterError(f"Unsupported binary operator: {operator}")

    def is_truthy(self, value: Any) -> bool:
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        if isinstance(value, int):
            return value != 0
        if isinstance(value, str):
            return value != ""
        if isinstance(value, list):
            return len(value) > 0
        return True
