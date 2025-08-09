#!/usr/bin/env python3

# USAGE:
# python3 compiler.py [input_file [output_file]]

import sys
from sly import Lexer, Parser
from colorama import Fore, Back, Style

#################### LEXER ####################

class ÇLexer(Lexer):
    
    # token definitions
    literals = {';', '+', '-', '*', '/', '(', ')', '{', '}', ',', '=', '%'}
    tokens = {STDIO, INT, MAIN, PRINTF, STRING, NUMBER, NAME, IF, COMP, WHILE}
    STDIO   = '#include <stdio.h>'
    INT     = 'int'
    MAIN    = 'main'
    PRINTF  = 'printf'
    IF      = 'if'
    WHILE   = 'while'
    STRING  = r'"[^"]*"'
    NUMBER  = r'\d+'
    COMP    = r'(==|!=|>=|<=|>|<)'
    NAME    = r'[a-z_]+'

    # ignored characters and patterns
    ignore = r' \t'
    ignore_newline = r'\n+'
    ignore_comment = r'//[^\n]*'

    # extra action for newlines
    def ignore_newline(self, t):
        self.lineno += t.value.count('\n')

    # error handling method
    def error(self, t):
        print(f"Illegal character '{t.value[0]}' in line {self.lineno}")
        self.index += 1

#################### PARSER ####################

class ÇParser(Parser):
    tokens = ÇLexer.tokens
    
    def __init__(self):
        self.symbol_table = []
        self.unused_symbol_table = []
        self.if_stack = []
        self.while_stack = []
        self.if_label_index = 1
        self.while_label_index = 1
        self.should_print_unused_symbols_colored = False
        
    
    def print_unused_symbols_colored(self):
        self.print_unused_symbols_colored = True
    
    # ----------------- errors ----------------
    def __error(self, msg, lineno=None):
        if lineno:
            msg += f' on line {lineno}'
        print('\n' + Fore.RED + 'error: ' + msg, file=sys.stderr)
        print(Fore.RED + 'Exiting due to parsing error ...' + Fore.WHITE)
        sys.exit(1)

    # ---------------- program ----------------

    @_('STDIO main')
    def program(self, p):
        if self.should_print_unused_symbols_colored: print(Fore.YELLOW)
        print(f'\n# symbol_table: {self.symbol_table}')
        print(f'# unused_symbol_table: {self.unused_symbol_table}')
        if self.should_print_unused_symbols_colored: print(Fore.WHITE)

    # ---------------- main ----------------

    @_('INT MAIN "(" ")" "{" statements "}"')
    def main(self, p):
        print('LOAD_CONST None')
        print('RETURN_VALUE')

    # ---------------- statements ----------------

    @_('statement statements')
    def statements(self, p):
        pass

    @_('')
    def statements(self, p):
        pass

    # ---------------- statement ----------------

    @_('printf')
    def statement(self, p):
        print()
    
    @_('declaration')
    def statement(self, p):
        print()
    
    @_('attribution')
    def statement(self, p):
        print()
    
    @_('if_st')
    def statement(self, p):
        print()
    
    @_('while_st')
    def statement(self, p):
        print()

    # ---------------- printf ----------------

    @_('STRING')
    def printf_format(self, p):
        print('LOAD_GLOBAL', 'print')
        print('LOAD_CONST', p.STRING)

    @_('PRINTF "(" printf_format "," expression ")" ";"')
    def printf(self, p):
        print('BINARY_MODULO')
        print('CALL_FUNCTION', 1)
        print('POP_TOP')

    # ---------------- declaration ---------------

    @_('INT NAME "=" expression ";"')
    def declaration(self, p):
        if p.NAME in self.symbol_table:
            self.__error(f'Cannot redeclare variable of name \'{p.NAME}\'', p.lineno)

        self.symbol_table.append(p.NAME)
        self.unused_symbol_table.append(p.NAME)
        print('STORE_NAME', p.NAME)


    # ---------------- attribution ---------------

    @_('NAME "=" expression ";"')
    def attribution(self, p):
        if p.NAME not in self.symbol_table:
            self.__error(f'Cannot attribute value to undeclared variable of name \'{p.NAME}\'', p.lineno)

        print('STORE_NAME', p.NAME)
        

    
    # ----------------    if      ----------------
    @_('expression COMP expression')
    def if_comparison(self, p):
        print('COMPARE_OP', p.COMP)
        print('POP_JUMP_IF_FALSE', f'NOT_IF_{self.if_label_index}')
        self.if_stack.append(self.if_label_index)
        self.if_label_index += 1

    @_('IF "(" if_comparison ")" "{" statements "}"')
    def if_st(self, p):
        print(f'NOT_IF_{self.if_stack.pop()}:')
    
    
    # ----------------    while      ----------------
    @_('WHILE')
    def before_while(self, p):
        print(f'BEGIN_WHILE_{self.while_label_index}:')
       
    @_('expression COMP expression')
    def while_comparison(self, p):
        print('COMPARE_OP', p.COMP)
        print('POP_JUMP_IF_FALSE', f'END_WHILE_{self.while_label_index}')
        self.while_stack.append(self.while_label_index)
        self.while_label_index += 1
    
    @_('before_while "(" while_comparison ")" "{" statements "}"')
    def while_st(self, p):
        index = self.while_stack.pop()
        print('JUMP_ABSOLUTE', f'BEGIN_WHILE_{index}')
        print(f'END_WHILE_{index}:')

    # ---------------- expression ----------------

    @_('expression "+" term')
    def expression(self, p):
        print('BINARY_ADD')

    @_('expression "-" term')
    def expression(self, p):
        print('BINARY_SUBTRACT')

    @_('term')
    def expression(self, p):
        pass

    # ---------------- term ----------------

    @_('term "*" factor')
    def term(self, p):
        print('BINARY_MULTIPLY')

    @_('term "/" factor')
    def term(self, p):
        print('BINARY_FLOOR_DIVIDE')

    @_('term "%" factor')
    def term(self, p):
        print('BINARY_MODULO')

    @_('factor')
    def term(self, p):
        pass

    # ---------------- factor ----------------

    @_('NUMBER')
    def factor(self, p):
        print('LOAD_CONST', p.NUMBER)

    @_('"(" expression ")"')
    def factor(self, p):
        pass
    
    @_('NAME')
    def factor(self, p):
        global variables
        if not p.NAME in self.symbol_table:
            self.__error(f'Cannot use variable of name \'{p.NAME}\' before assignment', p.lineno)
        
        if p.NAME in self.unused_symbol_table:
            self.unused_symbol_table.remove(p.NAME)

        print('LOAD_NAME', p.NAME)

#################### MAIN ####################

lexer = ÇLexer()
parser = ÇParser()

if len(sys.argv) > 1:
    sys.stdin = open(sys.argv[1], 'r')
    
    if len(sys.argv) > 2:
        if sys.argv[2] == 'compile-only':
            parser.print_unused_symbols_colored()
        else:
            sys.stdout = open(sys.argv[2], 'w')

text = sys.stdin.read()
parser.parse(lexer.tokenize(text))
