#!/usr/bin/env python3

# USAGE:
# python3 compiler.py [input_file [output_file]]

import sys
from sly import Lexer, Parser
from colorama import Fore, Back, Style

#################### LEXER ####################

class ÇLexer(Lexer):
    
    # token definitions
    literals = {';', '+', '-', '*', '/', '(', ')', '{', '}', ',', '=', '%', '[', ']'}
    tokens = {STDIO, INT, MAIN, PRINTF, STRING, NUMBER, NAME, IF, COMP, WHILE, BREAK, CONTINUE, VOID}
    STDIO   = '#include <stdio.h>'
    INT     = 'int'
    MAIN    = 'main'
    PRINTF  = 'printf'
    IF      = 'if'
    WHILE   = 'while'
    BREAK   = 'break'
    CONTINUE= 'continue'
    VOID    = 'void'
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
        self.should_print_unused_symbols_colored = True
    
    # ----------------- errors ----------------
    def __error(self, msg, lineno=None):
        if lineno:
            msg += f' on line {lineno}'
        print('\n' + Fore.RED + 'error: ' + msg, file=sys.stderr)
        print(Fore.RED + 'Exiting due to parsing error ...' + Fore.WHITE)
        sys.exit(1)

    # ---------------- program ----------------

    @_('stdio functions main')
    def program(self, p):
        if self.should_print_unused_symbols_colored: print(Fore.YELLOW)
        print(f'\n# symbol_table: {self.symbol_table}')
        print(f'# unused_symbol_table: {self.unused_symbol_table}')
        if self.should_print_unused_symbols_colored: print(Fore.WHITE)

    @_('function functions')
    def functions(self, p):
        pass
    
    @_('')
    def functions(self, p):
        pass

    @_('NAME')
    def function_name(self, p):
        print(".begin", p.NAME, end=" ")
    
    @_('')
    def after_paramenters(self, p):
        print()

    @_('VOID function_name "(" parameters after_paramenters ")" "{" statements "}"')
    def function(self, p):
        print('LOAD_CONST', 'None')
        print('RETURN_VALUE')
        print(".end")   
        print('# symbol_table', self.symbol_table) 
        print('# unused_symbol_table', self.unused_symbol_table) 
        print()
        self.symbol_table = []
        self.unused_symbol_table = []

    @_('parameter "," parameters')
    def parameters(self, p):
        pass

    @_('parameter')
    def parameters(self, p):
        pass
    
    @_('')
    def parameters(self, p):
        pass

    @_('INT NAME')
    def parameter(self, p):
        self.symbol_table.append(p.NAME)
        self.unused_symbol_table.append(p.NAME)
        print(p.NAME, end=" ")

    @_('STDIO')
    def stdio(self, p):
        print('LOAD_CONST', 0)
        print('LOAD_CONST', 'None')
        print('IMPORT_NAME', 'runtime')
        print('IMPORT_STAR')
        print()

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

    @_('break_st')
    def statement(self, p):
        print()

    @_('continue_st')
    def statement(self, p):
        print()

    @_('decl_array')
    def statement(self, p):
        print()
    
    @_('attr_array')
    def statement(self, p):
        print()

    @_('call')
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
        print('STORE_FAST', p.NAME)


    # ---------------- attribution ---------------

    @_('NAME "=" expression ";"')
    def attribution(self, p):
        if p.NAME not in self.symbol_table:
            self.__error(f'Cannot attribute value to undeclared variable of name \'{p.NAME}\'', p.lineno)

        print('STORE_FAST', p.NAME)
        

    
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


    # ----------------  break  ------------------
    @_('BREAK ";"')
    def break_st(self, p):
        if len(self.while_stack) == 0:
            self.__error(f'Cannot use break statement outside a loop', p.lineno)
        
        print('JUMP_ABSOLUTE', f'END_WHILE_{self.while_stack[-1]}')



    # ----------------  continue  ------------------j
    @_('CONTINUE ";"')
    def continue_st(self, p):
        if len(self.while_stack) == 0:
            self.__error(f'Cannot use continue statement outside a loop', p.lineno)
        
        print('JUMP_ABSOLUTE', f'BEGIN_WHILE_{self.while_stack[-1]}')

    
    # ----------  array declaration  ---------------
    @_('')
    def array_size(self, p):
        print('LOAD_NAME', 'array_zero')

    @_('INT NAME "[" "]" "=" "{" expressions "}" ";"')
    def decl_array(self, p):
        print('BUILD_LIST', p.expressions)
        print('STORE_NAME', p.NAME)

    @_('INT NAME "[" array_size expression "]" ";"')
    def decl_array(self, p):
        if p.NAME in self.symbol_table:
            self.__error(f'Cannot redeclare variable of name \'{p.NAME}\'', p.lineno)

        print('CALL_FUNCTION 1')
        print('STORE_NAME', p.NAME)
        self.symbol_table.append(p.NAME)
        # self.type_table.append("array")

    # ----------  array atttribution  ---------------
    @_('array_name "[" expression "]" "=" expression ";"')
    def attr_array(self, p):
        print('ROT_THREE')
        print('STORE_SUBSCR')
    
    @_('NAME')
    def array_name(self, p):
        print('LOAD_NAME', p.NAME)

    # ------------------ call --------------------
    @_('NAME')
    def call_name(self, p):
        print('LOAD_NAME', p.NAME)
    
    @_('call_name "(" arguments ")" ";"')
    def call(self, p):
        print('CALL_FUNCTION', p.arguments)
        print('POP_TOP')
    
    @_('expression "," arguments')
    def arguments(self, p):
        return 1 + p.arguments
    
    @_('expression')
    def arguments(self, p):
        return 1
    
    @_('')
    def arguments(self, p):
        return 0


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


    # --------------- expressions ---------
    @_('expression "," expressions')
    def expressions(self, p):
        return 1 + p.expressions

    @_('expression')
    def expressions(self, p):
        return 1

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

        print('LOAD_FAST', p.NAME)

    @_('array_name "[" expression "]"')
    def factor(self, p):
        print('BINARY_SUBSCR')
    
    @_('NAME')
    def factor_name(self, p):
        print('LOAD_NAME', p.NAME)

    @_('factor_name "(" arguments ")"')
    def factor(self, p):
        print('CALL_FUNCTION', p.arguments)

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
