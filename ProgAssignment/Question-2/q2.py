##################### BOILERPLATE BEGINS ############################# 
import sys

# Token types enumeration
##################### YOU CAN CHANGE THE ENUMERATION IF YOU WANT #######################
class TokenType:
    IDENTIFIER = "IDENTIFIER"
    KEYWORD = "KEYWORD"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    SYMBOL = "SYMBOL"

# Token hierarchy dictionary
token_hierarchy = {
    "move": TokenType.KEYWORD,
    "turn": TokenType.KEYWORD,
    "left": TokenType.KEYWORD,
    "right": TokenType.KEYWORD,
    "set": TokenType.KEYWORD,
    "print": TokenType.KEYWORD,
    "if": TokenType.KEYWORD,
    "else": TokenType.KEYWORD
}

# Valid symbols for this language
VALID_SYMBOLS = {";", "=", "<", ">"}

# helper function to check if it is a valid identifier
def is_valid_identifier(lexeme):
    if not lexeme:
        return False
    # Check if the first character is an underscore or a letter
    if not (lexeme[0].isalpha() or lexeme[0] == '_'):
        return False
    # Check the rest of the characters (can be letters, digits, or underscores)
    for char in lexeme[1:]:
        if not (char.isalnum() or char == '_'):
            return False
    return True

# Tokenizer function
def tokenize(source_code):
    tokens = []
    position = 0
    
    while position < len(source_code):
        # Helper function to check if a character is alphanumeric
        def is_alphanumeric(char):
            return char.isalpha() or char.isdigit() or (char == '_')
            
        char = source_code[position]
        
        # Check for whitespace and skip it
        if char.isspace():
            position += 1
            continue
            
        # Identifier and Keyword recognition
        if char.isalpha() or char == '_':
            lexeme = char
            position += 1
            while position < len(source_code) and is_alphanumeric(source_code[position]):
                lexeme += source_code[position]
                position += 1
                
            if lexeme in token_hierarchy:
                token_type = token_hierarchy[lexeme]
            else:
                # check if it is a valid identifier
                if is_valid_identifier(lexeme):
                    token_type = TokenType.IDENTIFIER
                else:
                    raise ValueError(f"Invalid identifier: {lexeme}")
                    
        # Integer or Float recognition
        elif char.isdigit():
            lexeme = char
            position += 1
            is_float = False
            
            while position < len(source_code):
                next_char = source_code[position]
                
                # checking if it is a float, or a full-stop
                if next_char == '.':
                    if is_float:
                        # Catch malformed floats like 3.14.15
                        raise ValueError(f"Invalid float format near {lexeme}.")
                    
                    if (position + 1 < len(source_code)):
                        next_next_char = source_code[position+1]
                        if next_next_char.isdigit():
                            is_float = True
                        else:
                            break
                            
                # checking for illegal identifier
                elif is_alphanumeric(next_char) and not next_char.isdigit():
                    while position < len(source_code) and is_alphanumeric(source_code[position]):
                        lexeme += source_code[position]
                        position += 1
                    if not is_valid_identifier(lexeme):
                        raise ValueError(f"Invalid identifier: {str(lexeme)}\nIdentifier can't start with digits")
                elif not next_char.isdigit():
                    break
                    
                lexeme += next_char
                position += 1
                
            token_type = TokenType.FLOAT if is_float else TokenType.INTEGER
            
        # Symbol recognition
        else:
            # Handle multi-character symbol '=='
            if char == '=' and position + 1 < len(source_code) and source_code[position + 1] == '=':
                lexeme = "=="
                position += 2
            elif char in VALID_SYMBOLS:
                lexeme = char
                position += 1
            else:
                raise ValueError(f"Unrecognized character: {char}")
                
            token_type = TokenType.SYMBOL
            
        tokens.append((token_type, lexeme))
        
    return tokens

########################## BOILERPLATE ENDS ###########################

def checkGrammar(tokens):
    """
    Syntactic analysis (CFG parser) — TO BE IMPLEMENTED BY THE STUDENT.
    Grammar:
        S          -> P
        P          -> statement P | epsilon
        statement  -> Move | Turn | Set | Print | If
        Move       -> move x ;
        Turn       -> turn left ; | turn right ;
        Set        -> set id = x ;
        Print      -> print x ;
        If         -> if x RelOp x Move ElsePart
        ElsePart   -> else Move | epsilon
        RelOp      -> < | > | ==
        x          -> integer | float | id
    """
    # write the code for syntactical analysis in this function using Recursive Descent
    # You CAN use other helper functions and create your own helper functions if needed
    # Raise a SyntaxError("message") if the token stream violates the grammar.

    state={'position':0, 'starting':["move", "turn", "set", "print", "if"]}

    def return_current():
        pos=state["position"]
        if pos<len(tokens):
            return tokens[pos]
        else:
            return None

    def matching(required_type, required_lexeme=None):
        pos=state["position"]
        token=return_current()
        if token is None:
            raise SyntaxError(f"Syntax Error: Expected ; when end of input")

        token_type,token_lex=token
        if token_type!=required_type:
            raise SyntaxError(f"Syntax Error: type of {token_lex} is {token_type}. Expected type is {required_type} for {required_lexeme}.")

        if required_lexeme is not None:
            if token_lex!=required_lexeme:
                if required_lexeme==";":
                    raise SyntaxError(f"Syntax Error: Missing semicolon ';' at the end.")
                else:
                    raise SyntaxError(f"Syntax Error: Expected {required_lexeme} instead of {token_lex}")

        state["position"]+=1

    def s_to_p_parse():

        pto_parse()
        ret_curr=return_current()
        if ret_curr is not None:
            raise SyntaxError(f"Syntax Error: There is an unused keyword '{ret_curr[1]}' in the input")

    def pto_parse():

        while 1:
            token=return_current()
            if token is None:
                break
            token_type,token_lex=token
            if token_type==TokenType.KEYWORD and token_lex in state["starting"]:
                parse_statement()
            else:
                break

    def parse_statement():
        token=return_current()
        token_type,token_lex=token

        if token_lex=="move":
            move_to_parse()
        elif token_lex=="turn":
            turn_to_parse()
        elif token_lex=="set":
            set_to_parse()
        elif token_lex=="print":
            print_to_parse()
        elif token_lex=="if":
            if_to_parse()

    def turn_to_parse():

        matching(TokenType.KEYWORD, "turn")
        token=return_current()

        if token and (token[1]=="left" or token[1]=="right"):
            matching(TokenType.KEYWORD, token[1])
        else:
            raise SyntaxError(f"Syntax error: Expected left or right")
        
        matching(TokenType.SYMBOL,";")

    def move_to_parse():
        matching(TokenType.KEYWORD, "move")    
        x_parse()

        matching(TokenType.SYMBOL, ";")

    def x_parse():

        token=return_current()

        tocheck=(TokenType.INTEGER, TokenType.FLOAT, TokenType.IDENTIFIER)

        if token and token[0] in tocheck:
                matching(token[0])
        else:
            if token:
                got=token[1]
            else:
                got="end of input"
            raise SyntaxError(f"SyntaxError: Expected integer, float, or identifier value. Got {got}")

    def print_to_parse():
        token=return_current()
        if token and token[0]==TokenType.KEYWORD and token[1]=="print":
            matching(TokenType.KEYWORD,"print")
            x_parse()
            matching(TokenType.SYMBOL,";")

    def elsepart():
        token=return_current()
        
        if token and token[0]==TokenType.KEYWORD and token[1]=="else":
            matching(TokenType.KEYWORD,"else")
            move_to_parse()


    def relop():
        token=return_current()
        if token and token[0]==TokenType.SYMBOL and (token[1]=="<" or token[1]==">" or token[1]=="=="):
            matching(TokenType.SYMBOL, token[1])
        else:
            raise SyntaxError(f"Syntax Error: Expected Relational Operators")

        
    def set_to_parse():
        matching(TokenType.KEYWORD,"set")

        matching(TokenType.IDENTIFIER)
        matching(TokenType.SYMBOL,"=")
        x_parse()

        matching(TokenType.SYMBOL,";")

    def if_to_parse():
        matching(TokenType.KEYWORD,"if")
        x_parse()
        relop()
        x_parse()

        move_to_parse()
        elsepart()

    try:
        s_to_p_parse()

        return True
    
    except SyntaxError as e:

        print(e)
        return False



    

# Test the tokenizer and parser
if __name__ == "__main__":
    # Read source code directly from standard input (stdin) for autograder compatibility
    source_code = sys.stdin.read().strip()
    
    # Exit gracefully if the program is empty
    if not source_code:
        sys.exit(0)
        
    try:
        # Step 1: Lexical Analysis
        tokens = tokenize(source_code)
        
        # Step 2: Print Tokens
        # The assignment dictates that all successfully recognized tokens must 
        # be printed BEFORE any Syntax Errors are thrown.
        for token in tokens:
            print(f"Token Type: {token[0]}, Token Value: {token[1]}")
            
        # Step 3: Syntactic Analysis
        checkGrammar(tokens)
        
    except ValueError as e:
        # Lexical Errors halt the program without printing partial tokens
        print(f"ValueError: {e}")
    except SyntaxError as e:
        # Syntactic Errors are printed after the token stream
        print(f"SyntaxError: {e}")