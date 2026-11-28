from dataclasses import dataclass
from decimal import Decimal
from typing import Any
from enum import Enum
from SCRCMD import SCRMiss2_CMD

@dataclass
class TreeNode:
    pass

@dataclass
class StatementSequence(TreeNode):
    sequence : list[TreeNode] = []

    def add(self, treenode : TreeNode):
        self.sequence.append(treenode)

    def __iter__(self):
        for treenode in self.sequence:
            yield treenode

    def __getitem__(self, i: int | slice):
        return self.sequence[i]

@dataclass
class Int(TreeNode):
    value : int

@dataclass
class Float(TreeNode):
    value : Decimal

    def ToFix16(self) -> int:
        return round(self.value * 16384)

@dataclass
class SCRCommandData():
    pass

@dataclass
class SCRVec2D_F(SCRCommandData):
    x : Float
    y : Float

@dataclass
class SCRVec3D_F(SCRCommandData):
    x : Float
    y : Float
    z : Float

@dataclass
class SCRRect(SCRVec3D_F):
    width : Float
    height : Float

@dataclass
class SCRVec2D_U(SCRCommandData):
    x : int
    y : int

@dataclass
class SCRVec3D_U(SCRCommandData):
    x : int
    y : int
    z : int

@dataclass
class SCRColor(SCRCommandData):
    r : int
    g : int
    b : int

@dataclass
class SCROneParam(SCRCommandData):
    param1 : Any

@dataclass
class SCRTwoParams(SCRCommandData):
    param1 : Any
    param2 : Any

@dataclass
class SCRFourParams(SCRCommandData):
    param1 : Any
    param2 : Any
    param3 : Any
    param4 : Any

@dataclass
class SCRCounter(TreeNode):
    name : str

class SCRCommandType(Enum):
    DECLARATION = 0,    # Before LEVELSTART: "PLAYER_PED", "CHAR_DATA", "COUNTER", "DECLARE_POLICELEVEL" etc
    EXECUTION = 1,      # After LEVELSTART: "CREATE_CHAR", "EXPLODE_LARGE", "ENABLE_CRANE" etc
    BOOLEAN = 2,        # Boolean command: "IS_CAR_WRECKED", "IS_CAR_IN_BLOCK", "HAS_BONUS_FINISHED" etc

@dataclass
class SCRCommand(TreeNode):
    id : SCRMiss2_CMD       # unique cmd type
    type : SCRCommandType   # declaration, execution or boolean type
    data : Any





# Specific commands

@dataclass
class PlayerPed(SCRCommandData):
    name : str
    coords : SCRVec3D_F
    remap : Int
    rotation : Int


@dataclass
class CreateChar(SCRCommandData):
    name : str
    coords : SCRVec3D_F
    remap : Int
    rotation : Int
    occupation : Int


# Subroutine and GoSub

@dataclass
class SubRoutine(TreeNode):
    name : str
    body : StatementSequence

@dataclass
class GoSub(TreeNode):
    sub_routine : SubRoutine


# Boolean stuff

class LogicalFunctionType(Enum):
    # BinaryLogicalFunctions:
    AND = 0,
    OR = 1,
    XOR = 2,          # only for future purposes (requires IF_JUMP modification in .exe)

    # UnaryLogicalFunctions:
    NOT = -1,

    # SCRCommand:
    SCR_COMMAND = 255     # boolean commands like "IS_CHAR_IN_ANY_MODEL" etc

class ComparisonOperatorType(Enum):

    S_LESS_I = SCRMiss2_CMD.SCRCMD_S_LESS_I, 
    S_LESS_S = SCRMiss2_CMD.SCRCMD_S_LESS_S, 
    S_LEQUAL_I = SCRMiss2_CMD.SCRCMD_S_LEQUAL_I,  
    S_LEQUAL_S = SCRMiss2_CMD.SCRCMD_S_LEQUAL_S, 
    S_GREATER_I = SCRMiss2_CMD.SCRCMD_S_GREATER_I, 
    S_GREATER_S = SCRMiss2_CMD.SCRCMD_S_GREATER_S, 
    S_GEQUAL_I = SCRMiss2_CMD.SCRCMD_S_GEQUAL_I, 
    S_GEQUAL_S = SCRMiss2_CMD.SCRCMD_S_GEQUAL_S, 
    S_EQUAL_I = SCRMiss2_CMD.SCRCMD_S_EQUAL_I, 
    S_EQUAL_S = SCRMiss2_CMD.SCRCMD_S_EQUAL_S,

    S_IS_S_MINUS_S = SCRMiss2_CMD.SCRCMD_S_IS_S_MINUS_S, 
    S_IS_S_PLUS_S = SCRMiss2_CMD.SCRCMD_S_IS_S_PLUS_S,
    S_IS_S_MINUS_I = SCRMiss2_CMD.SCRCMD_S_IS_S_MINUS_I, 
    S_IS_S_PLUS_I = SCRMiss2_CMD.SCRCMD_S_IS_S_PLUS_I,
    S_IS_S_DIV_I = SCRMiss2_CMD.SCRCMD_S_IS_S_DIV_I, 
    S_IS_S_MULT_I = SCRMiss2_CMD.SCRCMD_S_IS_S_MULT_I, 
    S_IS_S_MOD_I = SCRMiss2_CMD.SCRCMD_S_IS_S_MOD_I, 
    S_IS_S_DIV_S = SCRMiss2_CMD.SCRCMD_S_IS_S_DIV_S, 
    S_IS_S_MULT_S = SCRMiss2_CMD.SCRCMD_S_IS_S_MULT_S,
    S_IS_S_MOD_S = SCRMiss2_CMD.SCRCMD_S_IS_S_MOD_S,

@dataclass
class ComparisonOperator(TreeNode):
    type : ComparisonOperatorType
    operand_1 : Int | SCRCounter
    operand_2 : Int | SCRCounter
    operand_3 : Int | SCRCounter = None     # for "S_IS_S_PLUS_S" etc

@dataclass
class UnaryLogicalFunction(TreeNode):
    type : LogicalFunctionType
    expr_1 : "UnaryLogicalFunction" | "BinaryLogicalFunction" | ComparisonOperator | SCRCommand

@dataclass
class BinaryLogicalFunction(TreeNode):
    type : LogicalFunctionType
    expr_1 : UnaryLogicalFunction | "BinaryLogicalFunction" | ComparisonOperator | SCRCommand
    expr_2 : UnaryLogicalFunction | "BinaryLogicalFunction" | ComparisonOperator | SCRCommand



@dataclass
class While(TreeNode):
    condition : UnaryLogicalFunction | BinaryLogicalFunction | ComparisonOperator | SCRCommand
    body : StatementSequence

@dataclass
class If(TreeNode):
    condition : UnaryLogicalFunction | BinaryLogicalFunction | ComparisonOperator | SCRCommand
    body_true : StatementSequence
    body_else : StatementSequence = None

@dataclass
class DoWhileTrue(TreeNode):
    body : StatementSequence
    condition : UnaryLogicalFunction | BinaryLogicalFunction | ComparisonOperator | SCRCommand





def Build_IF_IFJUMPs(if_struct : If):
    
    if type(if_struct.condition) == UnaryLogicalFunction:
        if if_struct.condition.type == LogicalFunctionType.NOT:

            if type(if_struct.condition.expr_1) == SCRCommand:
                pass
            elif type(if_struct.condition.expr_1) == ComparisonOperator:
                pass
            else:
                raise
            
        else:
            raise