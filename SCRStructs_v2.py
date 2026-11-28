from dataclasses import dataclass
from decimal import Decimal
from typing import Any
from enum import Enum
from SCRCMD import SCRMiss2_CMD
from SCRTokenizer import Token

class SCRCommandType(Enum):
    DECLARATION = 0,    # Before LEVELSTART: "PLAYER_PED", "CHAR_DATA", "COUNTER", "DECLARE_POLICELEVEL" etc
    EXECUTION = 1,      # After LEVELSTART: "CREATE_CHAR", "EXPLODE_LARGE", "ENABLE_CRANE" etc
    BOOLEAN = 2,        # Boolean command: "IS_CAR_WRECKED", "IS_CAR_IN_BLOCK", "HAS_BONUS_FINISHED" etc

class SCRPointerType(Enum):
    CHAR = 0,   # including PLAYER_PED
    CAR = 1,
    OBJECT = 2,
    CRANE = 3,
    LIGHT = 4,
    DOOR = 5,
    CRUSHER = 6,
    COUNTER = 7,
    U16_INDEX = 8,
    GENERATOR = 9,
    ARROW = 10,


@dataclass
class TreeNode:
    type : SCRCommandType   # declaration, execution or boolean type
    cmd_this : int
    cmd_type : SCRMiss2_CMD       # unique cmd type
    cmd_next : int
    exec_mode : bool
    #pattern : list[Token]
    data_length : int
    data : list[Any]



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