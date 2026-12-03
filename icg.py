import lexer

#variables
instr_table = dict.fromkeys(['address', 'op', 'oprnd'])
memory_address = 1000


def A():
    if token == id:
        save = token
        lexer()
    if token == "=":
        lexer()
def E():
    gen_instr(POPM, get_address (save) )
    
    else error_message ( “= expected” )
    else error_massage ( “ id expected” )

def E():
    T()
    E_Prime()

def E_Prime():
    if token == "+":
        lexer()
        T()
        gen_instr (ADD, nil)
        E_Prime()

def T():
    F()
    T’()

def T’():
    if token == "*":
        lexer()
        F()
        gen_instr(MUL, nil)
        T’()

def F():
    if token == id:
        gen_instr(PUSHM, get_address(token))
        lexer()

        else error_message(“id expected”)

def gen_instr(op, oprnd):
#instr_address shows the current insturction address is global
    instr_table[instr_address].address = inst_address
    instr_table[instr_address].op = op
    instr_table[instr_address].oprnd = oprnd
    instr_address = Instr_address + 1

def while_statement()
    if token == "while":
        addr = instr_address
        gen_instr(“LABEL”, nil)
        lexer()
    if token == "(":
        lexer()
        C()
    if token += ")":
        lexer()
        S()
        gen_instr(JUMP, addr)
        back_patch (instr_address)
        lexer()

        else error_message (“ ) expected”)
    else error_message (“( expected”)

else error_message (“while expected”)


def C():
    E()
    if token in R:
        op = token
        lexer()
        E()
        # CONFUSED QUESTION
        case op of

< : gen_instr (LES, nil) 
push_jumpstack (instr_address); /* another stack need */
gen_instr (JUMPZ, nil);
> : /* you need to do other operators*/
== :
!= :
etc.
} endcase
}
else error_message (“ R token expected”);
}

def back_patch(jump_addr):
    addr = pop_jumpstack()
    instr_table[addr].oprn = jump_addr

def I():
    if token == "if":
        lexer()
    if token == "(":
        lexer()
        C()
    if token =+ ")":
        lexer()
        S()
        back_patch(instr_address)
    if token == "fi":
        lexer()
else error_messgage (“endif expected “);
}
else error_message (“) expected “);
};
else error_message (“( expected”);
}
else error_message (“if expected”);