"""Recursive descent parser for TinyLang.

Converts a token stream into an AST. Handles operator precedence,
associativity, and all TinyLang syntactic constructs.
"""

from .tokens import Token, TokenType
from .ast_nodes import (
    Program, IntegerLiteral, FloatLiteral, StringLiteral,
    BooleanLiteral, NullLiteral, ArrayLiteral, DictLiteral,
    Identifier, BinaryOp, UnaryOp, LogicalOp, ComparisonOp,
    Assignment, CompoundAssignment, CallExpression, IndexExpression,
    DotExpression, PipeExpression, ArrowFunction,
    LetDeclaration, FunctionDeclaration, ReturnStatement,
    IfStatement, WhileStatement, ForStatement,
    BreakStatement, ContinueStatement,
    TryCatchStatement, ThrowStatement, ImportStatement,
    ExpressionStatement, IndexAssignment,
)
from .errors import ParseError


class Parser:
    """Parses TinyLang tokens into an AST."""

    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def error(self, message: str) -> ParseError:
        token = self.current()
        return ParseError(message, token.line, token.column)

    def current(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF

    def peek(self) -> Token:
        return self.current()

    def peek_type(self) -> TokenType:
        return self.current().type

    def advance(self) -> Token:
        token = self.current()
        self.pos += 1
        return token

    def expect(self, token_type: TokenType, message: str = "") -> Token:
        token = self.current()
        if token.type != token_type:
            msg = message or f"Expected {token_type.name}, got {token.type.name}"
            raise self.error(msg)
        return self.advance()

    def match(self, *types: TokenType) -> Token | None:
        if self.current().type in types:
            return self.advance()
        return None

    def skip_newlines(self):
        while self.current().type == TokenType.NEWLINE:
            self.advance()

    def at_statement_end(self) -> bool:
        return self.current().type in (
            TokenType.NEWLINE, TokenType.SEMICOLON,
            TokenType.EOF, TokenType.RBRACE,
        )

    def consume_statement_end(self):
        if self.current().type == TokenType.SEMICOLON:
            self.advance()
        while self.current().type == TokenType.NEWLINE:
            self.advance()

    # --- Entry point ---

    def parse(self) -> Program:
        program = Program()
        self.skip_newlines()
        while self.current().type != TokenType.EOF:
            stmt = self.parse_statement()
            if stmt is not None:
                program.statements.append(stmt)
            self.consume_statement_end()
        return program

    # --- Statements ---

    def parse_statement(self):
        self.skip_newlines()
        tt = self.peek_type()

        if tt == TokenType.LET or tt == TokenType.CONST:
            return self.parse_let_declaration()
        elif tt == TokenType.FN:
            # Check if named function (fn NAME ...) or anonymous expression (fn(...) ...)
            next_pos = self.pos + 1
            # Skip newlines after fn
            while next_pos < len(self.tokens) and self.tokens[next_pos].type == TokenType.NEWLINE:
                next_pos += 1
            if next_pos < len(self.tokens) and self.tokens[next_pos].type == TokenType.IDENTIFIER:
                return self.parse_function_declaration()
            else:
                return self.parse_expression_statement()
        elif tt == TokenType.RETURN:
            return self.parse_return_statement()
        elif tt == TokenType.IF:
            return self.parse_if_statement()
        elif tt == TokenType.WHILE:
            return self.parse_while_statement()
        elif tt == TokenType.FOR:
            return self.parse_for_statement()
        elif tt == TokenType.BREAK:
            token = self.advance()
            return BreakStatement(line=token.line, column=token.column)
        elif tt == TokenType.CONTINUE:
            token = self.advance()
            return ContinueStatement(line=token.line, column=token.column)
        elif tt == TokenType.TRY:
            return self.parse_try_catch()
        elif tt == TokenType.THROW:
            return self.parse_throw_statement()
        elif tt == TokenType.IMPORT:
            return self.parse_import_statement()
        elif tt == TokenType.EOF:
            return None
        else:
            return self.parse_expression_statement()

    def parse_let_declaration(self) -> LetDeclaration:
        token = self.advance()  # let or const
        is_const = token.type == TokenType.CONST
        name_token = self.expect(TokenType.IDENTIFIER, "Expected variable name")
        value = None
        if self.match(TokenType.ASSIGN):
            value = self.parse_expression()
        return LetDeclaration(
            name=name_token.value, value=value, is_const=is_const,
            line=token.line, column=token.column,
        )

    def parse_function_declaration(self) -> FunctionDeclaration:
        token = self.advance()  # fn
        name_token = self.expect(TokenType.IDENTIFIER, "Expected function name")
        self.expect(TokenType.LPAREN, "Expected '(' after function name")
        params, defaults = self.parse_param_list()
        self.expect(TokenType.RPAREN, "Expected ')' after parameters")
        body = self.parse_block()
        return FunctionDeclaration(
            name=name_token.value, params=params, body=body, defaults=defaults,
            line=token.line, column=token.column,
        )

    def parse_param_list(self) -> tuple[list[str], list]:
        params = []
        defaults = []
        has_default = False
        while self.peek_type() != TokenType.RPAREN:
            if params:
                self.expect(TokenType.COMMA, "Expected ',' between parameters")
            name = self.expect(TokenType.IDENTIFIER, "Expected parameter name")
            params.append(name.value)
            if self.match(TokenType.ASSIGN):
                has_default = True
                defaults.append(self.parse_expression())
            else:
                if has_default:
                    raise self.error("Non-default parameter after default parameter")
                defaults.append(None)
        return params, defaults

    def parse_return_statement(self) -> ReturnStatement:
        token = self.advance()  # return
        value = None
        if not self.at_statement_end():
            value = self.parse_expression()
        return ReturnStatement(value=value, line=token.line, column=token.column)

    def parse_if_statement(self) -> IfStatement:
        token = self.advance()  # if
        condition = self.parse_expression()
        then_body = self.parse_block()
        else_body = []
        self.skip_newlines()
        if self.match(TokenType.ELSE):
            self.skip_newlines()
            if self.peek_type() == TokenType.IF:
                else_body = [self.parse_if_statement()]
            else:
                else_body = self.parse_block()
        return IfStatement(
            condition=condition, then_body=then_body, else_body=else_body,
            line=token.line, column=token.column,
        )

    def parse_while_statement(self) -> WhileStatement:
        token = self.advance()  # while
        condition = self.parse_expression()
        body = self.parse_block()
        return WhileStatement(
            condition=condition, body=body,
            line=token.line, column=token.column,
        )

    def parse_for_statement(self) -> ForStatement:
        token = self.advance()  # for
        var_token = self.expect(TokenType.IDENTIFIER, "Expected loop variable")
        self.expect(TokenType.IN, "Expected 'in' in for loop")
        iterable = self.parse_expression()
        body = self.parse_block()
        return ForStatement(
            variable=var_token.value, iterable=iterable, body=body,
            line=token.line, column=token.column,
        )

    def parse_try_catch(self) -> TryCatchStatement:
        token = self.advance()  # try
        try_body = self.parse_block()
        self.skip_newlines()
        self.expect(TokenType.CATCH, "Expected 'catch' after try block")
        catch_var = ""
        if self.peek_type() == TokenType.IDENTIFIER:
            catch_var = self.advance().value
        catch_body = self.parse_block()
        return TryCatchStatement(
            try_body=try_body, catch_var=catch_var, catch_body=catch_body,
            line=token.line, column=token.column,
        )

    def parse_throw_statement(self) -> ThrowStatement:
        token = self.advance()  # throw
        value = self.parse_expression()
        return ThrowStatement(value=value, line=token.line, column=token.column)

    def parse_import_statement(self) -> ImportStatement:
        token = self.advance()  # import
        module = self.expect(TokenType.STRING, "Expected module path string").value
        alias = ""
        if self.match(TokenType.AS):
            alias = self.expect(TokenType.IDENTIFIER, "Expected alias name").value
        return ImportStatement(
            module=module, alias=alias,
            line=token.line, column=token.column,
        )

    def parse_block(self) -> list:
        self.skip_newlines()
        self.expect(TokenType.LBRACE, "Expected '{'")
        self.skip_newlines()
        statements = []
        while self.peek_type() != TokenType.RBRACE and self.peek_type() != TokenType.EOF:
            stmt = self.parse_statement()
            if stmt is not None:
                statements.append(stmt)
            self.consume_statement_end()
        self.expect(TokenType.RBRACE, "Expected '}'")
        return statements

    def parse_expression_statement(self) -> ExpressionStatement:
        expr = self.parse_expression()
        return ExpressionStatement(
            expression=expr, line=expr.line, column=expr.column,
        )

    # --- Expressions (ordered by precedence, lowest first) ---

    def parse_expression(self):
        return self.parse_assignment()

    def parse_assignment(self):
        left = self.parse_pipe()

        # Compound assignment
        if self.peek_type() in (
            TokenType.PLUS_ASSIGN, TokenType.MINUS_ASSIGN,
            TokenType.STAR_ASSIGN, TokenType.SLASH_ASSIGN,
        ):
            op_token = self.advance()
            value = self.parse_assignment()
            if isinstance(left, Identifier):
                return CompoundAssignment(
                    target=left, op=op_token.value, value=value,
                    line=op_token.line, column=op_token.column,
                )
            raise self.error("Invalid compound assignment target")

        # Simple assignment
        if self.match(TokenType.ASSIGN):
            value = self.parse_assignment()
            if isinstance(left, Identifier):
                return Assignment(
                    target=left, value=value,
                    line=left.line, column=left.column,
                )
            elif isinstance(left, IndexExpression):
                return IndexAssignment(
                    obj=left.obj, index=left.index, value=value,
                    line=left.line, column=left.column,
                )
            raise self.error("Invalid assignment target")

        return left

    def parse_pipe(self):
        left = self.parse_logical_or()
        while self.match(TokenType.PIPE):
            right = self.parse_logical_or()
            left = PipeExpression(
                value=left, function=right,
                line=left.line, column=left.column,
            )
        return left

    def parse_logical_or(self):
        left = self.parse_logical_and()
        while self.peek_type() == TokenType.OR:
            op = self.advance()
            right = self.parse_logical_and()
            left = LogicalOp(
                left=left, op="or", right=right,
                line=op.line, column=op.column,
            )
        return left

    def parse_logical_and(self):
        left = self.parse_logical_not()
        while self.peek_type() == TokenType.AND:
            op = self.advance()
            right = self.parse_logical_not()
            left = LogicalOp(
                left=left, op="and", right=right,
                line=op.line, column=op.column,
            )
        return left

    def parse_logical_not(self):
        if self.peek_type() == TokenType.NOT:
            op = self.advance()
            operand = self.parse_logical_not()
            return UnaryOp(
                op="not", operand=operand,
                line=op.line, column=op.column,
            )
        return self.parse_comparison()

    def parse_comparison(self):
        left = self.parse_addition()
        if self.peek_type() in (
            TokenType.EQ, TokenType.NEQ,
            TokenType.LT, TokenType.GT,
            TokenType.LTE, TokenType.GTE,
        ):
            op = self.advance()
            right = self.parse_addition()
            return ComparisonOp(
                left=left, op=op.value, right=right,
                line=op.line, column=op.column,
            )
        return left

    def parse_addition(self):
        left = self.parse_multiplication()
        while self.peek_type() in (TokenType.PLUS, TokenType.MINUS):
            op = self.advance()
            right = self.parse_multiplication()
            left = BinaryOp(
                left=left, op=op.value, right=right,
                line=op.line, column=op.column,
            )
        return left

    def parse_multiplication(self):
        left = self.parse_power()
        while self.peek_type() in (TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op = self.advance()
            right = self.parse_power()
            left = BinaryOp(
                left=left, op=op.value, right=right,
                line=op.line, column=op.column,
            )
        return left

    def parse_power(self):
        base = self.parse_unary()
        if self.peek_type() == TokenType.POWER:
            op = self.advance()
            # Right-associative
            exponent = self.parse_power()
            return BinaryOp(
                left=base, op="**", right=exponent,
                line=op.line, column=op.column,
            )
        return base

    def parse_unary(self):
        if self.peek_type() == TokenType.MINUS:
            op = self.advance()
            operand = self.parse_unary()
            return UnaryOp(
                op="-", operand=operand,
                line=op.line, column=op.column,
            )
        if self.peek_type() == TokenType.NOT:
            op = self.advance()
            operand = self.parse_unary()
            return UnaryOp(
                op="not", operand=operand,
                line=op.line, column=op.column,
            )
        return self.parse_postfix()

    def parse_postfix(self):
        expr = self.parse_primary()
        while True:
            if self.peek_type() == TokenType.LPAREN:
                self.advance()
                args = self.parse_argument_list()
                self.expect(TokenType.RPAREN, "Expected ')' after arguments")
                expr = CallExpression(
                    callee=expr, arguments=args,
                    line=expr.line, column=expr.column,
                )
            elif self.peek_type() == TokenType.LBRACKET:
                self.advance()
                index = self.parse_expression()
                self.expect(TokenType.RBRACKET, "Expected ']' after index")
                expr = IndexExpression(
                    obj=expr, index=index,
                    line=expr.line, column=expr.column,
                )
            elif self.peek_type() == TokenType.DOT:
                self.advance()
                attr = self.expect(TokenType.IDENTIFIER, "Expected attribute name")
                expr = DotExpression(
                    obj=expr, attribute=attr.value,
                    line=expr.line, column=expr.column,
                )
            else:
                break
        return expr

    def parse_argument_list(self) -> list:
        args = []
        self.skip_newlines()
        while self.peek_type() != TokenType.RPAREN:
            if args:
                self.expect(TokenType.COMMA, "Expected ',' between arguments")
                self.skip_newlines()
            args.append(self.parse_expression())
            self.skip_newlines()
        return args

    def parse_primary(self):
        token = self.current()

        if token.type == TokenType.INTEGER:
            self.advance()
            return IntegerLiteral(value=token.value, line=token.line, column=token.column)

        if token.type == TokenType.FLOAT:
            self.advance()
            return FloatLiteral(value=token.value, line=token.line, column=token.column)

        if token.type == TokenType.STRING:
            self.advance()
            return StringLiteral(value=token.value, line=token.line, column=token.column)

        if token.type == TokenType.BOOLEAN:
            self.advance()
            return BooleanLiteral(value=token.value, line=token.line, column=token.column)

        if token.type == TokenType.NULL:
            self.advance()
            return NullLiteral(line=token.line, column=token.column)

        if token.type == TokenType.IDENTIFIER:
            self.advance()
            return Identifier(name=token.value, line=token.line, column=token.column)

        if token.type == TokenType.FN:
            # Anonymous function: fn(params) { body }
            return self.parse_anonymous_function()

        if token.type == TokenType.LPAREN:
            return self.parse_paren_or_arrow()

        if token.type == TokenType.LBRACKET:
            return self.parse_array_literal()

        if token.type == TokenType.LBRACE:
            return self.parse_dict_literal()

        raise self.error(f"Unexpected token: {token.type.name} ({token.value!r})")

    def parse_anonymous_function(self) -> FunctionDeclaration:
        token = self.advance()  # fn
        self.expect(TokenType.LPAREN, "Expected '(' for anonymous function")
        params, defaults = self.parse_param_list()
        self.expect(TokenType.RPAREN, "Expected ')'")
        body = self.parse_block()
        return FunctionDeclaration(
            name="<anonymous>", params=params, body=body, defaults=defaults,
            line=token.line, column=token.column,
        )

    def parse_paren_or_arrow(self):
        """Parse parenthesized expression or arrow function."""
        # Try arrow function: (params) => expr
        saved = self.pos
        try:
            self.advance()  # (
            params = []
            if self.peek_type() == TokenType.IDENTIFIER:
                params.append(self.advance().value)
                while self.match(TokenType.COMMA):
                    params.append(self.expect(TokenType.IDENTIFIER).value)
            self.expect(TokenType.RPAREN)
            if self.peek_type() == TokenType.ARROW:
                self.advance()  # =>
                if self.peek_type() == TokenType.LBRACE:
                    body_stmts = self.parse_block()
                    # Return the body as a function
                    return FunctionDeclaration(
                        name="<arrow>", params=params, body=body_stmts,
                        defaults=[None] * len(params),
                        line=self.tokens[saved].line,
                        column=self.tokens[saved].column,
                    )
                else:
                    body = self.parse_expression()
                    return ArrowFunction(
                        params=params, body=body,
                        line=self.tokens[saved].line,
                        column=self.tokens[saved].column,
                    )
        except (ParseError, IndexError):
            pass

        # Fallback to parenthesized expression
        self.pos = saved
        self.advance()  # (
        expr = self.parse_expression()
        self.expect(TokenType.RPAREN, "Expected ')'")
        return expr

    def parse_array_literal(self) -> ArrayLiteral:
        token = self.advance()  # [
        self.skip_newlines()
        elements = []
        while self.peek_type() != TokenType.RBRACKET:
            if elements:
                self.expect(TokenType.COMMA, "Expected ',' between array elements")
                self.skip_newlines()
            if self.peek_type() == TokenType.RBRACKET:
                break  # trailing comma
            elements.append(self.parse_expression())
            self.skip_newlines()
        self.expect(TokenType.RBRACKET, "Expected ']'")
        return ArrayLiteral(elements=elements, line=token.line, column=token.column)

    def parse_dict_literal(self) -> DictLiteral:
        token = self.advance()  # {
        self.skip_newlines()
        pairs = []
        while self.peek_type() != TokenType.RBRACE:
            if pairs:
                self.expect(TokenType.COMMA, "Expected ',' between dict entries")
                self.skip_newlines()
            if self.peek_type() == TokenType.RBRACE:
                break  # trailing comma
            key = self.parse_expression()
            self.expect(TokenType.COLON, "Expected ':' after dict key")
            value = self.parse_expression()
            pairs.append((key, value))
            self.skip_newlines()
        self.expect(TokenType.RBRACE, "Expected '}'")
        return DictLiteral(pairs=pairs, line=token.line, column=token.column)
