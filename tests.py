import io
from contextlib import redirect_stdout

import pytest
from analizer import Analizer
from parser import Parser
from generator import Generator
from ast_structures import (
    Program, PackageDeclaration, ImportDeclaration, ClassDeclaration,
    MethodDeclaration, VariableDeclaration, ConstantDeclaration,
    Assignment, MethodCall, WhileStatement, DoWhileStatement,
    ForStatement, IfStatement, Block, BinaryOperation,
    NumberLiteral, StringLiteral, CharLiteral, Identifier, ReturnStatement,
    DeclarationGroup, CastExpression,
)


# =====================================================================
# ФИКСТУРЫ
# =====================================================================

@pytest.fixture
def lexer():
    return Analizer()


def parse_code(code: str) -> Program:
    """Вспомогательная функция: токенизация + парсинг"""
    analizer = Analizer()
    tokens = analizer.tokenize(code)
    parser = Parser(tokens)
    return parser.parse()


def test_numeric_token_pairs_and_lines(lexer):
    tokens = lexer.tokenize('/* heading\n */\ndouble x = .5, y = 1., z = 2e-3;')
    assert all(isinstance(token, tuple) and len(token) == 2 for token in tokens)
    assert [token for token in tokens if token[0] == 'NUMBER'] == [
        ('NUMBER', '.5'), ('NUMBER', '1.'), ('NUMBER', '2e-3'),
    ]
    assert lexer.token_lines == [3] * len(tokens)


def test_grouped_declarators_preserve_dimensions_and_lines(lexer):
    tokens = lexer.tokenize("int a = (int) .5,\n b[][], c = a;")
    group = Parser(tokens, lexer.token_lines).parse().statements[0]
    assert isinstance(group, DeclarationGroup)
    a, b, c = group.declarations
    assert [(d.name, d.var_type, d._line) for d in (a, b, c)] == [
        ('a', 'int', 1), ('b', 'int[][]', 2), ('c', 'int', 2),
    ]
    assert isinstance(a.value, CastExpression)
    assert a.value.target_type == 'int'
    assert c.value == Identifier('a')


# =====================================================================
# 1. ТЕСТИРОВАНИЕ ЛЕКСИЧЕСКОГО АНАЛИЗАТОРА (Analizer)
# =====================================================================

class TestLexer:
    @pytest.mark.parametrize("source,expected_type,expected_val", [
        ("public", "MODIFIER", "public"),
        ("private", "MODIFIER", "private"),
        ("static", "MODIFIER", "static"),
        ("int", "TYPE", "int"),
        ("boolean", "TYPE", "boolean"),
        ("String", "TYPE", "String"),
        ("while", "KEYWORD", "while"),
        ("for", "KEYWORD", "for"),
        ("if", "KEYWORD", "if"),
        ("else", "KEYWORD", "else"),
        ("const", "KEYWORD", "const"),
        ("myVar_123", "IDENTIFIER", "myVar_123"),
        ("123", "NUMBER", "123"),
        ("3.1415", "NUMBER", "3.1415"),
        ("1e-5", "NUMBER", "1e-5"),
        ("2.5E+10", "NUMBER", "2.5E+10"),
        ('"Hello, World!"', "STRING_LITERAL", '"Hello, World!"'),
        ('"Escaped \\" quote"', "STRING_LITERAL", '"Escaped \\" quote"'),
        ("'a'", "CHAR_LITERAL", "'a'"),
        ("'\\n'", "CHAR_LITERAL", "'\\n'"),
        ("+", "OPERATOR", "+"),
        ("==", "OPERATOR", "=="),
        ("!=", "OPERATOR", "!="),
        ("&&", "OPERATOR", "&&"),
        ("||", "OPERATOR", "||"),
        (";", "DELIMITER", ";"),
        ("{", "DELIMITER", "{"),
        ("}", "DELIMITER", "}"),
    ])
    def test_single_tokens(self, lexer, source, expected_type, expected_val):
        tokens = lexer.tokenize(source)
        assert len(tokens) == 1
        assert tokens[0] == (expected_type, expected_val)

    def test_comments_removal(self, lexer):
        code = """
        // Однострочный комментарий
        int x = 5; /* Многострочный
        комментарий */
        // Еще один комментарий
        x = x + 1;
        """
        tokens = lexer.tokenize(code)
        # Ожидаем только токены без комментариев
        values = [t[1] for t in tokens]
        assert "//" not in "".join(values)
        assert "Многострочный" not in "".join(values)
        assert values == ["int", "x", "=", "5", ";", "x", "=", "x", "+", "1", ";"]

    def test_whitespace_handling(self, lexer):
        code = "   int   \t\n  a   =   10  ;  \n "
        tokens = lexer.tokenize(code)
        assert [t[1] for t in tokens] == ["int", "a", "=", "10", ";"]

    def test_illegal_character(self, lexer):
        code = "int a = @;"
        with pytest.raises(SyntaxError, match="Illegal character '@'"):
            lexer.tokenize(code)


# =====================================================================
# 2. ПОЗИТИВНОЕ ТЕСТИРОВАНИЕ СИНТАКСИСА И AST (Parser)
# =====================================================================

class TestParserValid:
    def test_package_and_imports(self):
        code = """
        package com.example.project;
        import java.util.Scanner;
        import java.lang.Math;
        """
        ast = parse_code(code)
        assert len(ast.statements) == 3
        assert isinstance(ast.statements[0], PackageDeclaration)
        assert ast.statements[0].name == "com.example.project"
        assert isinstance(ast.statements[1], ImportDeclaration)
        assert ast.statements[1].path == "java.util.Scanner"
        assert isinstance(ast.statements[2], ImportDeclaration)
        assert ast.statements[2].path == "java.lang.Math"

    def test_variable_declarations(self):
        code = """
        int a;
        double b = 3.14;
        String s = "hello";
        const int MAX = 100;
        """
        ast = parse_code(code)
        assert len(ast.statements) == 4

        # int a;
        assert isinstance(ast.statements[0], VariableDeclaration)
        assert ast.statements[0].var_type == "int"
        assert ast.statements[0].name == "a"
        assert ast.statements[0].value is None

        # double b = 3.14;
        assert isinstance(ast.statements[1], VariableDeclaration)
        assert ast.statements[1].var_type == "double"
        assert ast.statements[1].name == "b"
        assert isinstance(ast.statements[1].value, NumberLiteral)

        # const int MAX = 100;
        assert isinstance(ast.statements[3], ConstantDeclaration)
        assert ast.statements[3].var_type == "int"
        assert ast.statements[3].name == "MAX"
        assert isinstance(ast.statements[3].value, NumberLiteral)

    def test_assignment_and_method_call(self):
        code = """
        x = 42;
        System.out.println(x);
        obj.doSomething();
        """
        ast = parse_code(code)
        assert len(ast.statements) == 3

        assert isinstance(ast.statements[0], Assignment)
        assert ast.statements[0].target == "x"

        assert isinstance(ast.statements[1], MethodCall)
        assert ast.statements[1].target == "System.out.println"
        assert len(ast.statements[1].args) == 1

        assert isinstance(ast.statements[2], MethodCall)
        assert ast.statements[2].target == "obj.doSomething"
        assert len(ast.statements[2].args) == 0

    def test_while_loop(self):
        code = """
        while (count > 0) {
            count = count - 1;
        }
        """
        ast = parse_code(code)
        stmt = ast.statements[0]
        assert isinstance(stmt, WhileStatement)
        assert isinstance(stmt.condition, BinaryOperation)
        assert stmt.condition.operator == ">"
        assert len(stmt.body.statements) == 1

    def test_do_while_loop(self):
        code = """
        do {
            x = x + 1;
        } while (x < 10);
        """
        ast = parse_code(code)
        stmt = ast.statements[0]
        assert isinstance(stmt, DoWhileStatement)
        assert isinstance(stmt.condition, BinaryOperation)
        assert stmt.condition.operator == "<"
        assert len(stmt.body.statements) == 1

    def test_for_loop(self):
        code = """
        for (int i = 0; i < 5; i = i + 1) {
            System.out.println(i);
        }
        """
        ast = parse_code(code)
        stmt = ast.statements[0]
        assert isinstance(stmt, ForStatement)
        assert isinstance(stmt.init, VariableDeclaration)
        assert stmt.init.name == "i"
        assert isinstance(stmt.condition, BinaryOperation)
        assert isinstance(stmt.update, Assignment)
        assert len(stmt.body.statements) == 1

    def test_if_else(self):
        code = """
        if (x == 0) {
            return 0;
        } else {
            return 1;
        }
        """
        ast = parse_code(code)
        stmt = ast.statements[0]
        assert isinstance(stmt, IfStatement)
        assert isinstance(stmt.condition, BinaryOperation)
        assert isinstance(stmt.then_branch, Block)
        assert isinstance(stmt.else_branch, Block)

    def test_nested_blocks(self):
        code = """
        {
            int inside = 1;
            {
                inside = 2;
            }
        }
        """
        ast = parse_code(code)
        assert len(ast.statements) == 1
        outer_block = ast.statements[0]
        assert isinstance(outer_block, Block)
        assert len(outer_block.statements) == 2
        assert isinstance(outer_block.statements[1], Block)


# =====================================================================
# 3. НЕГАТИВНОЕ ТЕСТИРОВАНИЕ: ПРОВЕРКА ОШИБОК СИНТАКСИСА (Parser)
# =====================================================================

class TestParserErrors:
    def test_unexpected_eof(self):
        code = "public class Main {"
        with pytest.raises(SyntaxError, match="Неожиданный конец файла \\(EOF\\)"):
            parse_code(code)

    def test_missing_semicolon(self):
        # Файл внезапно закончился без точки с запятой
        code = "int x = 5"
        with pytest.raises(SyntaxError, match="Неожиданный конец файла \\(EOF\\)"):
            parse_code(code)

    def test_invalid_start_of_statement(self):
        code = "+ 123;"
        with pytest.raises(SyntaxError, match="Неизвестное начало выражения"):
            parse_code(code)

    def test_invalid_primary_expression(self):
        code = "int x = class;"
        with pytest.raises(SyntaxError, match="Ожидалось число, строка или идентификатор"):
            parse_code(code)

    def test_invalid_package_syntax(self):
        code = "package ;"
        with pytest.raises(SyntaxError, match="Ожидался тип токена IDENTIFIER"):
            parse_code(code)

    def test_broken_while_condition(self):
        # Ожидался DELIMITER '(', но получен IDENTIFIER 'x'
        code = "while x > 0) { }"
        with pytest.raises(SyntaxError, match="Ожидался тип токена DELIMITER"):
            parse_code(code)

    def test_missing_while_in_do_while(self):
        # Ожидался KEYWORD 'while', но получен DELIMITER '('
        code = "do { x = 1; } (x > 0);"
        with pytest.raises(SyntaxError, match="Ожидался тип токена KEYWORD"):
            parse_code(code)


# =====================================================================
# 4. ИНТЕГРАЦИОННЫЕ ТЕСТЫ (ПОЛНЫЕ ПРОГРАММЫ)
# =====================================================================

class TestEndToEnd:
    def test_coursework_sample_program(self):
        """Тест программы из отчета курсового проекта (стр. 32)"""
        code = """
        public class Main {
            public static void main(String[] args) {
                int x = 5;
                while (x > 0) {
                    System.out.println(x);
                    x = x - 1;
                }
            }
        }
        """
        ast = parse_code(code)
        assert len(ast.statements) == 1
        cls = ast.statements[0]
        assert isinstance(cls, ClassDeclaration)
        assert cls.name == "Main"
        assert cls.modifiers == ["public"]

        # Метод main
        assert len(cls.body) == 1
        method = cls.body[0]
        assert isinstance(method, MethodDeclaration)
        assert method.name == "main"
        assert method.return_type == "void"
        assert method.modifiers == ["public", "static"]

        # Внутри main
        body = method.body.statements
        assert len(body) == 2
        assert isinstance(body[0], VariableDeclaration)
        assert isinstance(body[1], WhileStatement)

    def test_multiple_methods_and_complex_flow(self):
        code = """
        class MathUtils {
            public int calculate(int a) {
                int result = 0;
                for (int i = 0; i < a; i = i + 1) {
                    if (i == 2) {
                        result = result + 10;
                    }
                }
                return result;
            }
        }
        """
        ast = parse_code(code)
        assert len(ast.statements) == 1
        cls = ast.statements[0]
        assert cls.name == "MathUtils"
        method = cls.body[0]
        assert method.name == "calculate"
        assert method.return_type == "int"
        assert len(method.body.statements) == 3  # result decl, for loop, return
        assert isinstance(method.body.statements[2], ReturnStatement)

# =====================================================================
# 5. РАСШИРЕННЫЕ ТЕСТЫ ГРАНИЧНЫХ СЛУЧАЕВ И ГЕНЕРАТОРА
# =====================================================================

class TestEdgeCasesAndGenerator:

    def test_for_loop_empty_sections(self):
        """Проверка цикла for с пустыми секциями: for (;;) и for (; cond; )"""
        code_infinite = "for (;;) { x = 1; }"
        ast = parse_code(code_infinite)
        stmt = ast.statements[0]
        assert isinstance(stmt, ForStatement)
        assert stmt.init is None
        assert stmt.condition is None
        assert stmt.update is None

        code_cond_only = "for (; x > 0; ) { x = x - 1; }"
        ast_cond = parse_code(code_cond_only)
        assert ast_cond.statements[0].condition is not None

    def test_for_loop_with_existing_variable(self):
        """Цикл for, где счетчик не объявляется заново (без типа int)"""
        code = "for (i = 0; i < 10; i = i + 1) { }"
        ast = parse_code(code)
        assert isinstance(ast.statements[0].init, Assignment)
        assert ast.statements[0].init.target == "i"

    def test_else_if_ladder(self):
        """Лесенка else if"""
        code = """
        if (x == 1) {
            y = 10;
        } else if (x == 2) {
            y = 20;
        } else {
            y = 30;
        }
        """
        ast = parse_code(code)
        if_stmt = ast.statements[0]
        assert isinstance(if_stmt, IfStatement)
        # В ветке else лежит следующий IfStatement
        assert isinstance(if_stmt.else_branch, IfStatement)
        assert isinstance(if_stmt.else_branch.else_branch, Block)

    def test_method_without_modifiers(self):
        """Метод без public/private/static"""
        code = "void simpleMethod() { return; }"
        ast = parse_code(code)
        method = ast.statements[0]
        assert isinstance(method, MethodDeclaration)
        assert method.modifiers == []
        assert method.return_type == "void"
        assert method.name == "simpleMethod"
        assert isinstance(method.body.statements[0], ReturnStatement)
        assert method.body.statements[0].value is None

    def test_ast_printer_smoke_test(self):
        """Проверка, что print_ast не падает с ошибками ни на одном узле"""
        code = """
        public class Test {
            public static void main(String[] args) {
                const int C = 10;
                int a = 5;
                if (a > 0) {
                    a = a - 1;
                }
                do {
                    a = a + 1;
                } while (a < 5);
                return;
            }
        }
        """
        ast = parse_code(code)
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            Parser.print_ast(ast)
        output = buffer.getvalue()
        assert "Class: Test" in output
        assert "Method: main" in output
        assert "ConstantDecl" in output

    def test_generator_cpp_output(self):
        """Тест генератора C++: проверяем базовый перевод"""
        code = """
        public class Main {
            public static void main(String[] args) {
                int x = 5;
                System.out.println(x);
            }
        }
        """
        ast = parse_code(code)
        generator = Generator()
        cpp_code = generator.generate(ast)

        # Проверяем ключевые черты эквивалентного C++
        assert "#include <iostream>" in cpp_code
        assert "int main()" in cpp_code
        assert "int x = 5;" in cpp_code
        assert "std::cout <<" in cpp_code
        assert "return 0;" in cpp_code

    def test_println_string_concatenation_unrolling(self):
        """Проверка, что бинарный плюс внутри println разворачивается в поток <<"""
        code = """
        public class Main {
            public static void main(String[] args) {
                int x = 5;
                System.out.println("x = " + x + ";");
            }
        }
        """
        ast = parse_code(code)
        cpp_code = Generator().generate(ast)
        # Проверяем, что вместо ("x = " + x + ";") сгенерировалась потоковая цепочка
        assert '<< "x = " << x << ";"' in cpp_code
        assert "#include <iostream>" in cpp_code

    def test_math_library_generation(self):
        """Проверка замены Math.* на std::* и подключения <cmath>"""
        code = """
        public class Main {
            public static void main(String[] args) {
                double val = Math.sqrt(16.0);
            }
        }
        """
        ast = parse_code(code)
        cpp_code = Generator().generate(ast)
        assert "#include <cmath>" in cpp_code
        assert "std::sqrt(16.0)" in cpp_code
