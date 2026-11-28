from dataclasses import dataclass
from SCRStructs_v2 import *
from SCRCMD import SCRMiss2_CMD

def IntToDword(integer : int):  # low endian unsigned
    b1 = integer % 256
    b2 = (integer >> 8) % 256
    b3 = (integer >> 16) % 256
    b4 = (integer >> 24) % 256
    return bytes([b1, b2, b3, b4])

def IntToWord(integer : int):  # low endian unsigned
    # ensure that it's a u16 type
    if integer > 0xFFFF:
        raise Exception(f"Number {integer} cannot be converted to 'word' type.")
    
    b1 = integer % 256
    b2 = integer // 256
    return bytes([b1, b2])

def convert_to_bytes(data_list : list):
    bytes_list = []
    for data in data_list:
        if type(data) == Int:
            bytes_list.append(IntToWord(data.value))
        elif type(data) == Float:
            bytes_list.append(IntToDword(data.ToFix16()))

    return bytes([bytes_list])

#@dataclass
#class PreProcessedCommand():
#    cmd_type : SCRMiss2_CMD
#    length : int
#    #cmd_metadata : bytes    # two words: cmd_this and cmd_type
#    #cmd_data : bytes

@dataclass
class SCRPointer():
    type : SCRPointerType
    name : str
    base_pointer : int

@dataclass
class Compiler():
    def __init__(self, tree : StatementSequence):
        self.tree = tree

        self.base_pointer_list = []     # at 0x0
        self.script_data = []           # at 0x2EE0

        self.pointer = 0           # binary pointer
        self.base_pointer_idx = 1  # index

        self.exec_mode = False

        self.precompiled_cmd_list = []  # do not include cmd_this, cmd_type, cmd_next nor exec_mode


    def add_data(self, data):
        self.base_pointer_list.append(self.pointer)
        self.script_data.append(data)
        
        self.pointer += len(data)
        self.base_pointer_idx += 1


    def compile(self):
        for treenode in self.tree:
            # TODO
            cmd_header_data = bytes([IntToWord(treenode.cmd_this), IntToWord(treenode.cmd_type), IntToWord(treenode.cmd_next), IntToWord(treenode.exec_mode)])



            

def main():
    pass


if __name__ == "__main__":
    main()