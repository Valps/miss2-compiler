from SCRTokenizer import Tokenizer, TokenType, Token
from SCRGrammar import SCR_TOKEN_RULES_STR
from SCRCMD import SCRMiss2_CMD
from SCRStructs_v2 import *
from dataclasses import dataclass

LOGICAL_COMMANDS = [
    "IF", "WHILE", "WHILE_EXEC", "WHILE_TRUE"
]

LOGICAL_OPERATORS = [       # 'NOT' is treated separately
    "AND", "OR"
]

def get_grammar() -> list[list[Token]]:
    grammar_list = []
    for pattern in SCR_TOKEN_RULES_STR:
        grammar_list.append(list(Tokenizer(pattern))[:-1])
    
    return grammar_list


def compare_patterns(self, pattern_1 : list[Token], pattern_2 : list[Token]):
    length = len(pattern_1)
    if length == len(pattern_2):
        for i in range(length):
            if pattern_1[i].type != pattern_2[i].type:
                return False
            if  pattern_1[i].type == TokenType.COMMAND and pattern_1[i].value != pattern_2[i].value:
                return False
        return True
    return False

class LogicalType(Enum):
    IF = 0,
    WHILE = 1,
    WHILE_EXEC = 2,
    WHILE_TRUE = 3,

@dataclass
class LogicalIndex():
    type : LogicalType
    start_idx : int

@dataclass
class LogicalStack():

    def __init__(self):
        self.stack = []

    def push(self, item : LogicalIndex):
        self.stack.append(item)

    def pop(self, expected_types : list[int]):
        if self.stack[-1].type in expected_types:
            return self.stack.pop()
        else:
            raise RuntimeError


@dataclass
class Parser:

    def __init__(self, tokens : list[Token]):
        self.tokens = tokens
        self.next_token_idx = 0    # pointer to the next token to be consumed
        self.rules = get_grammar()

    def peek(self, skip: int = 0) -> TokenType | None:
        peek_at = self.next_token_idx + skip
        if peek_at < len(self.tokens):
            return self.tokens[peek_at]
        else:
            return None
        
    def eat(self, expected_token_types: list[TokenType]) -> Token:
        """Return the next token if it's of a expected type. Raise an error otherwise."""
        next_token = self.tokens[self.next_token_idx]
        self.next_token_idx += 1       # do this later depending on the pattern found
        if next_token.type not in expected_token_types:
            types_expected = [ str(token_type) for token_type in expected_token_types ]
            raise RuntimeError(f"Expected {', '.join(types_expected)} types, but ate {next_token!r}.")
        return next_token
    
    def safe_eat(self) -> Token:
        """Return the next token."""
        next_token = self.tokens[self.next_token_idx]
        self.next_token_idx += 1       # do this later depending on the pattern found
        return next_token
    

    def search_for_default_pattern(self, command : Token, start_idx : int = 0, end_idx : int = -1):
        """Default pattern: Command, and then stuff"""

        if end_idx == -1:
            rules_list = self.rules[start_idx : ]
        else:
            rules_list = self.rules[start_idx : end_idx]

        i = start_idx

        for pattern in rules_list:

            if command.type == pattern[0].type: # first token must be an opcode/command
                return (pattern, i)

            i += 1

        raise RuntimeError(f"Pattern not found for command {command.value}")
    
    def get_curr_token_list_with_size(self, pattern_size : int):
        return [ self.peek(i) for i in range(pattern_size) ]

    def get_scrcmd_pattern_from(self, curr_token : Token):
        id = 0
        while True:
            pattern, id = self.search_for_default_pattern(curr_token, id) # raise exception if nothing found
            pattern_len = len(pattern)
            our_pattern = self.get_curr_token_list_with_size(pattern_len)

            if compare_patterns(pattern, our_pattern):
                return (id, pattern, pattern_len)
            
    def get_operator_pattern_from(self, curr_token : Token):
        """Manual search for comparison operators"""
        if self.peek(1).type == TokenType.STRING:
            size = 3
        elif self.peek(2).type == TokenType.STRING:
            size = 4
        else:
            RuntimeError(f"Comparison operator pattern not found at line {curr_token.line}.")

        for id in range(SCRMiss2_CMD.SCRCMD_S_LESS_I, SCRMiss2_CMD.SCRCMD_S_EQUAL_S + 1):
            pattern = self.rules[id]
            pattern_len = len(pattern)
            our_pattern = self.get_curr_token_list_with_size(pattern_len)

            if compare_patterns(pattern, our_pattern):
                return (id, pattern, pattern_len)
        
        RuntimeError(f"Comparison operator pattern not found at line {curr_token.line}.")

        

    def parse(self):

        logical_stack = LogicalStack([])
        
        exec_mode = False
        base_pointer = 1
        finished = False

        while not finished:
            
            curr_token = self.eat([TokenType.COMMAND, TokenType.STRING])

            if curr_token.type == TokenType.COMMAND:

                if curr_token.value not in LOGICAL_COMMANDS:
                    
                    id, pattern, size = self.get_scrcmd_pattern_from(curr_token)

                else:
                    # BOOLEAN stuff

                    if curr_token.value == "IF":

                        "IF ( ( HAS_CHARACTER_DIED (c) ) OR ( IS_CHARACTER_IN_MODEL (player1, TANK) ) )"
                        "IF ( ( num = 5 ) OR ( num3 = num4 ) )"

                        num_open_brackets = 0

                        while self.peek().type == TokenType.OPEN_BRACKET:
                            self.safe_eat()
                            num_open_brackets += 1

                        num_binary_logical_operators = num_open_brackets - 1



                        for j in reversed(range(num_open_brackets)):  # iterate over boolean statements

                            negate = False

                            next_token = self.eat([TokenType.COMMAND, TokenType.STRING])

                            # register base pointer for the command
                            command_base_ptr = base_pointer
                            base_pointer += 1

                            # handle "NOT" token
                            if next_token.type == TokenType.COMMAND and next_token.value == "NOT":
                                negate = True

                                # register base pointer for this NOT operator
                                TreeNode(SCRCommandType.EXECUTION, base_pointer, SCRMiss2_CMD.SCRCMD_NOT, -5, exec_mode, 4, None)
                                base_pointer += 1

                                self.eat([TokenType.OPEN_BRACKET])
                                num_open_brackets += 1

                            # get pattern
                            if next_token.type == TokenType.COMMAND:
                                id, pattern, size = self.get_scrcmd_pattern_from(curr_token)
                            elif next_token.type == TokenType.STRING:
                                id, pattern, size = self.get_operator_pattern_from(curr_token)

                            # advance pointer
                            for _ in range(size):
                                self.safe_eat()

                            # now close bracket
                            self.eat([TokenType.CLOSE_BRACKET])
                            num_open_brackets -= 1

                            # close bracket again if it was negated
                            if negate:
                                self.eat([TokenType.CLOSE_BRACKET])
                                num_open_brackets -= 1

                            # now look for possible logical operators (AND, OR)
                            if j > 0:
                                logical_op_token = self.eat([TokenType.COMMAND])
                                if logical_op_token.value in LOGICAL_OPERATORS:
                                    logical_operator = logical_op_token.value
                                    self.eat([TokenType.OPEN_BRACKET])
                                    num_open_brackets += 1
                                else:
                                    RuntimeError(f"Unrecognized token '{logical_op_token.value}' at line {curr_token.line}.")
                            else:
                                # TODO: handle cmd_next for IF_JUMP

                                logical_stack.push(LogicalIndex(LogicalType.IF, base_pointer))
                                pass



                    elif curr_token.value == "WHILE" or curr_token.value == "WHILE_EXEC":
                        if curr_token.value == "WHILE_EXEC":
                            exec_mode = True

                        # TODO
                        pass
                    

            elif curr_token.type == TokenType.STRING:
                if self.peek(1).type == TokenType.EQUAL and self.peek(2).type == TokenType.COMMAND:
                    # CREATE_CHAR
                    # CREATE_CHAR_INSIDE_CAR
                    # CREATE_SOUND etc
                    pass
                elif self.peek(1).type == TokenType.COLON:
                    # function
                    pass
                else:
                    raise RuntimeError(f"Expected 'EQUAL' type, but found {self.peek(1).type!r}.")
                

            elif curr_token.type == TokenType.ENDIF:
                pass

            elif curr_token.type == TokenType.ENDWHILE:
                pass
                
            
