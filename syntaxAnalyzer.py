#imports
import lexer
import sys

# Tells the parser to keep going, false just prints tokens
SWITCH = True
# list of (type, lexeme, line) imported from the tokenize function in lexer
tokens = []
# index of the current token
pos = 0
# the output file
out = None
#saves the current type, has underscore at end cuz it shouldnt be easily edited
# current_type = None

# list of qualifiers
QUALIFIERS = ('integer', 'boolean')
# lis of operations
OPERATORS = ('==', '!=', '>', '<', '<=', '>=')
#list of relop instructuions
RELOP_INSTR = {'<': 'LES', '>': 'GRT', '==': 'EQU','!=': 'NEQ', '<=': 'LEQ', '>=': 'GEQ'}

# special error class for when parsing fails
class ParseError(Exception):
	pass

# test file input & output storage variables

test_input = 'over21Test.txt'
# test_input = 'hardInput.txt'
# test_input = 'hardInput.txt'
test_output = 'over21Output.txt'
# test_input = 'test.txt'
# test_output = 'output.txt'

#### Starts stuff for ICG

# lexeme -> {'address': ..., 'type': ...} 
# this is the format for the dictionary
symbol_table = {}

# this will track the memory address
memory_address = 10000

# creating an array to stor ethe instructions for the gen instructions ufnction
# formatting note: index 1 is the first instruction bcuz the instructions say so lol
instr_table = [None] * 1001
instr_address = 1

#this helps do jumping :))
jump_stack = []

# define left which is like pour tracker for one side of tyhe expression
left = ''

#helper functions

# returns current positions type
def cur_type(): 
	return tokens[pos][0]
# returns current positions lexeme
def cur_lex():  
	return tokens[pos][1]
# returns current line 
def cur_line(): 
	return tokens[pos][2]

# true if the current token is this keyword or seperator or operator
def is_(lexeme):
	# making it easier to read
    type, lexeme_name, _ = tokens[pos]
	# if type is a keyword, check regardless of case that the lexeme matches one of the lexemes 
    if type == 'keyword':
        return lexeme_name.lower() == lexeme
    return type in ('separator', 'operator') and lexeme_name == lexeme

# writes the token to the output file
def show_token():
    if SWITCH and cur_type() != 'eof':
        out.write(f'Token: {cur_type().capitalize():<12} Lexeme: {cur_lex()}\n')

# moves to the next token instead of using lexer since that wasn't working
def advance():
    global pos
    if cur_type() != 'eof':
        pos += 1
        show_token()

# prints the rule of the function to the output file if switch is true 
def rule(text):
    if SWITCH:
        out.write(text + '\n')

# formattig for error messages 
def error(kind, msg):
    lex = cur_lex() if cur_type() != 'eof' else 'end of file'
    if cur_type() == 'unknown':
        kind = 'Invalid token'
    raise ParseError(f'Syntax Error ({kind}) | line {cur_line()} | '
                     f'token: {cur_type()} | lexeme: {lex} | {msg}')

# current token must be this lexeme, advance or print an error
def expect(lexeme):
    if is_(lexeme):
        advance()
    else:
        error('Missing/unexpected symbol', f"expected '{lexeme}'")

# helper for building a statement
def starts_statement():
    return (cur_type() == 'identifier' or
            any(is_(x) for x in ('{', 'if', 'return', 'put', 'get', 'while')))

# symbol table helpers

# checks whether an ID is already in the table
def lookup(lexeme):
    return lexeme in symbol_table

# insert an ID if there isnt already one in the table
def insert(lexeme, type_):
    # using global so that a new local variable isnt created and this function uses the one at the top
    global memory_address
    #check if lexeme already exists using lookup funct
    #gives an error if it does
    if lookup(lexeme):
        error('Error', f"'{lexeme}' is already declared")
    #inserts this lexeme into the symbol table yay
    symbol_table[lexeme] = {'address': memory_address, 'type': type_}
    #increments memory address so its ready to be given to the next insert
    memory_address += 1

# uhh function for generating instructions and filling the instr table
def gen_instr(op, oprnd=None):
    global instr_address
    # the instruct table only hoolds 1000 instructions, this crashes it if we pass that much
    if instr_address >= len(instr_table):
        error('Too Many Instructions', 'Instruction table is full')
    instr_table[instr_address] = {'address': instr_address, 'op': op, 'oprnd': oprnd}
    instr_address += 1

# function for type checking, adding ints both should be ints
def check_arithmetic(left, right):
    if left != 'integer' or right != 'integer':
        error('Different Types', f'arithmetic needs to integers, got {left} and {right}')

# appends to the jumpstack 
def push_jumpstack(addr):
    jump_stack.append(addr)

# pops from tyhe jumpstack
def pop_jumpstack():
    return jump_stack.pop()

# backpatch to help with jumping
def back_patch(jump_address):
    addr = pop_jumpstack()
    jump_addr = instr_table[addr]['oprnd']

# function that prints the instructions
def print_instructions():
    out.write('\nAssembly Code Listing\n')
    for i in range(1, instr_address):
        ins = instr_table[i]
        if ins['oprnd'] is None:
            out.write(f'{ins["address"]:<5}{ins["op"]}\n')
        else:
            out.write(f'{ins["address"]:<5}{ins["op"]} {ins["oprnd"]}\n')

#prints out symbol table 
def print_symbol_table():
    out.write('\nSymbol Table\n')
    out.write(f'{"Identifier":<15}{"MemoryLocation":<17}Type\n')
    for lexeme, info in symbol_table.items():
        out.write(f'{lexeme:<15}{info["address"]:<17}{info["type"]}\n')
    


#Naming Conventions:
# * when printing a statement, capitalize functions and if they are a function prime write as "Function Prime"
# * when naming functions the names are lowercase and use snake case (ex: snake_case)
# * if a function has a name that is a keyword, write "function" then the keyword (ex: function_keyword)
# * if a function has a name that is shortened capital letters, the function will be named the full word and lowercase (ex: IDs is named identifier)
# * all functions are single words (ex: expression rather than expressions)

# starting functions

def rat26f():
    rule('<Rat26F> -> @ <Opt Declaration List> @ <Statement List>')
    expect('@')
    opt_declaration_list()
    expect('@')
    statement_list()
    if cur_type() != 'eof':
        error('Unexpected token', 'extra tokens after the end of the program')

def empty():
    rule('<Empty> -> epsilon')

def opt_declaration_list():
    if cur_type() == 'keyword' and cur_lex().lower() in QUALIFIERS:
        rule('<Opt Declaration List> -> <Declaration List>')
        declaration_list()
    else:
        rule('<Opt Declaration List> -> <Empty>')
        empty()

def opt_parameter_list():
    if cur_type() == 'identifier':
        rule('<Opt Parameter List> -> <Parameter List>')
        parameter_list()
    else:
        rule('<Opt Parameter List> -> <Empty>')
        empty()

# functions and parameters
def function():
    rule('<Function> -> function <Identifier> ( <Opt Parameter List> ) <Opt Declaration List> <Body>')
    expect('function')
    identifier()
    expect('(')
    opt_parameter_list()
    expect(')')
    opt_declaration_list()
    body()

def parameter_list():
    rule('<Parameter List> -> <Parameter> <Parameter List Prime>')
    parameter()
    parameter_list_prime()

def parameter_list_prime():
    if is_(','):
        rule('<Parameter List Prime> -> , <Parameter List>')
        advance()
        parameter_list()
    else:
        rule('<Parameter List Prime> -> epsilon')

def parameter():
    rule('<Parameter> -> <IDs> <Qualifier>')
    identifiers()
    qualifier()

def qualifier():                    # your old one was misspelled "quantifier"
    rule('<Qualifier> -> integer | boolean')
    if cur_type() == 'keyword' and cur_lex().lower() in QUALIFIERS:
        current_type = cur_lex().lower()
        advance()
        return current_type
        
    else:
        error('Missing type', "expected 'integer' or 'boolean'")

def body():
    rule('<Body> -> { <Statement List> }')
    expect('{')
    statement_list()
    expect('}')

#Declarations and ID's

def declaration_list():
    rule('<Declaration List> -> <Declaration> ; <Declaration List Prime>')
    declaration()
    expect(';')
    declaration_list_prime()

def declaration_list_prime():
    if cur_type() == 'keyword' and cur_lex().lower() in QUALIFIERS:
        rule('<Declaration List Prime> -> <Declaration List>')
        declaration_list()
    else:
        rule('<Declaration List Prime> -> epsilon')

def declaration():
    rule('<Declaration> -> <Qualifier> <IDs>')
    t = qualifier()
    #giving the type to ID so it knows which type it has bcuz it needs to different stuff w it depending on the tyep
    identifiers(t)

def identifiers(current_type=None, read=False):
    rule('<IDs> -> <Identifier> <IDs Prime>')
    # save name so its easier to read
    name = cur_lex()
    identifier(current_type)
    if read:
        gen_instr('STDIN')
        gen_instr('POPM', symbol_table[name]['address'])
    identifiers_prime(current_type, read)

def identifiers_prime(current_type=None, read=False):
    if is_(','):
        rule('<IDs Prime> -> , <IDs>')
        advance()
        identifiers(current_type)
    else:
        rule('<IDs Prime> -> epsilon')

def identifier(current_type=None):                   
    # check if current_type is not an ID
    if cur_type() != 'identifier':
        error('No Identifier', 'expected an identifier')
    #saves the name of the current lexeme
    name = cur_lex()
    #if there is a type, then insert the id and the type into the symbol table :))
    if current_type != None:
        insert(name, current_type)
    else:
        if not lookup(name):
            error('Confused', f"'{name}' used before declaration")
    advance()

    
# Statements

def statement_list():
    rule('<Statement List> -> <Statement> <Statement List Prime>')
    statement()
    statement_list_prime()

def statement_list_prime():
    if starts_statement():          # NOT "token != None", which would try to parse a } as a statement
        rule('<Statement List Prime> -> <Statement List>')
        statement_list()
    else:
        rule('<Statement List Prime> -> epsilon')

def statement():
    if is_('{'):
        rule('<Statement> -> <Compound>');  compound()
    elif cur_type() == 'identifier':
        rule('<Statement> -> <Assign>');    assign()
    elif is_('if'):
        rule('<Statement> -> <If>');        function_if()
    elif is_('return'):
        rule('<Statement> -> <Return>');    function_return()
    elif is_('put'):
        rule('<Statement> -> <Print>');     function_print()
    elif is_('get'):
        rule('<Statement> -> <Scan>');      scan()
    elif is_('while'):
        rule('<Statement> -> <While>');     function_while()
    else:
        error('Invalid statement', 'expected the start of a statement')

def compound():
    rule('<Compound> -> { <Statement List> }')
    expect('{')
    statement_list()
    expect('}')

def assign():
    global left
    rule('<Assign> -> <Identifier> = <Expression> ;')
    # saves name so easier to read
    print('in assign')
    name = cur_lex()
    identifier()
    expect('=')
    t = expression(left)
    if symbol_table[name]['type'] != t:
        error('Different Types', f"cannot assign {t} to '{name}' which is {symbol_table[name]['type']}")
    # gen instru to POPM
    gen_instr('POPM', symbol_table[name]['address'])
    expect(';')

def function_if():
    rule('<If> -> if ( <Condition> ) <Statement> <If Prime>')
    expect('if')
    expect('(')
    condition()
    expect(')')
    statement()
    if_prime()

def if_prime():
    if is_('fi'):
        rule('<If Prime> -> fi')
        advance()
        # the instruction after the body for JUMPZ
        # this is for if the if condition is false
        back_patch(instr_address)
    elif is_('else'):
        rule('<If Prime> -> else <Statement> fi')
        advance()
        # this starts the else condition
        # when the if is false, we jump here to the else condition
        #this is helped by the backpatch before which tells us to jump here
        back_patch(instr_address + 1)
        # push the address so we know where to jump
        push_jumpstack(instr_address)
        # this is the jump instruction
        gen_instr('JUMP')
        statement()
        expect('fi')
        # this is where to jump if we went through the if body as normal,
        # and skipped the else
        back_patch(instr_address)
    else:
        error('Missing symbol', "expected 'fi' or 'else'")

def function_return():
    rule('<Return> -> return <Return Prime>')
    expect('return')
    return_prime()

def return_prime():
    global left
    if is_(';'):
        rule('<Return Prime> -> ;')
        advance()
    else:
        rule('<Return Prime> -> <Expression> ;')
        expression(left)
        expect(';')

def function_print():
    global left
    rule('<Print> -> put ( <Expression> ) ;')
    expect('put')
    expect('(')
    expression(left)
    # gen instr for STD OUT
    gen_instr('STDOUT')
    expect(')')
    expect(';')

def scan():
    rule('<Scan> -> get ( <IDs> ) ;')
    expect('get')
    expect('(')
    identifiers(read=True)
    expect(')')
    expect(';')

def function_while():
    rule('<While> -> while ( <Condition> ) <Statement>')
    addr = instr_address
    expect('while')
    expect('(')
    condition()
    expect(')')
    statement()
    gen_instr('JUMP', addr)
    back_patch(instr_address)

# Conditions and expressions

def condition():
    global left
    rule('<Condition> -> <Expression> <Relop> <Expression>')
    left = expression(left)
    op = relop()
    # HELP
    right = expression(left)
    if left != right:
        error('Different Types', f'cannot compare {left} with {right}')
    # gen instr for relop
    gen_instr(RELOP_INSTR[op])
    # pushes to the jujpstakc
    push_jumpstack(instr_address)
    gen_instr('JUMPZ')

def relop():
    rule('<Relop> -> == | != | > | < | <= | >=')
    if cur_type() == 'operator' and cur_lex() in OPERATORS:
        # save current operator
        op = cur_lex()
        advance()
        return op
    else:
        error('Missing operator', 'expected a relational operator')

def expression(left_tracker):
    global left
    left_tracker = left
    rule('<Expression> -> <Term> <Expression Prime>')
    # save as var for tyep checking
    print("in expression")
    print()
    left = term(left_tracker)
    print(left)
    return expression_prime(left)

def expression_prime(left_tracker):
    global left
    left_tracker = left
    print('in expression prime')
    if is_('+') or is_('-'):
        rule(f'<Expression Prime> -> {cur_lex()} <Term> <Expression Prime>')
        # chooses which operator 
        if cur_lex() == '+':
            op = 'ADD' 
        else:
            op = 'SUB' 
        advance()
        # saving as var for type checking
        right = term(left_tracker)
        check_arithmetic(left, right)
        gen_instr(op)
        # is an integer after 
        return expression_prime('integer')
    else:
        rule('<Expression Prime> -> epsilon')
        print(left)
        return left

def term(left_tracker):
    global left
    left_tracker = left
    rule('<Term> -> <Factor> <Term Prime>')
    # saving as var for type checking
    # left = 
    factor(left_tracker)
    print('in term and left = ', left)
    return term_prime(left_tracker)

def term_prime(left_tracker):
    global left
    left_tracker = left
    print('in term prime and left = ', left)
    if is_('*') or is_('/'):
        rule(f'<Term Prime> -> {cur_lex()} <Factor> <Term Prime>')
        # defining operator
        if cur_lex() == '*':
            op = 'MUL'
        else:
            op = 'DIV'
        advance()
        factor(left_tracker)
        gen_instr(op)
        # the result will be an integer so we return that
        return term_prime('integer')
    else:
        rule('<Term Prime> -> epsilon')
        return left

def factor(left_tracker):
    global left
    left_tracker = left
    if is_('-'):
        rule('<Factor> -> - <Primary>')
        advance()
        # pushes 0
        gen_instr('PUSHI', 0)
        # then pushes the # and saves to a var to help w type checking
        left = primary()
        check_arithmetic('integer', left)
        # now subtracts
        gen_instr('SUB')
    else:
        rule('<Factor> -> <Primary>')
        left = primary()
        print('in factor and left =', left)

def primary():
    global left
    if cur_type() == 'identifier':
        rule('<Primary> -> <Identifier> <Primary Prime>')
        # easier to read, get name for gen instru
        name = cur_lex()
        identifier()
        # generates instruction for PUSHM
        gen_instr('PUSHM', symbol_table[name]['address'])
        primary_prime()
        return symbol_table[name]['type']
    elif cur_type() == 'integer':
        
        print('in primary')
        rule('<Primary> -> <Integer>')
        # generates instruction for PUHSI
        gen_instr('PUSHI', int(cur_lex()))  
        advance()
        return 'integer'
    elif is_('('):
        rule('<Primary> -> ( <Expression> )')
        advance()
        t = expression(left)
        expect(')')
        return t
    elif is_('true'):
        rule('<Primary> -> true')
        advance()
        return 'boolean'
    elif is_('false'):
        rule('<Primary> -> false')
        advance()
        return 'boolean'
    else:
        error('Invalid expression', 'expected an identifier, number, ( , true or false')

def primary_prime():
    if is_('('):
        rule('<Primary Prime> -> ( <IDs> )')
        advance()
        identifiers()
        expect(')')
    else:
        rule('<Primary Prime> -> epsilon')

# Driver 

def run(in_name, out_name):
    global tokens, pos, out
    with open(in_name, 'r') as f:
        tokens = lexer.tokenize(f.read())
    pos = 0
    with open(out_name, 'w') as out:
        try:
            show_token()                 # print the first token
            rat26f()
            out.write('\nParsing finished: no syntax errors found.\n')
            # print functions for the output file
            print_instructions()
            print_symbol_table()
        except ParseError as e:
            out.write('\n' + str(e) + '\n')   # error type, line, token, lexeme

if __name__ == '__main__':
    infile = sys.argv[1] if len(sys.argv) > 1 else test_input
    outfile = sys.argv[2] if len(sys.argv) > 2 else test_output
    run(infile, outfile)



	
