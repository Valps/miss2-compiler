from SCRStructs import *

class CMD_DATA():
    cmd_this : int
    cmd_type : SCRMiss2_CMD
    cmd_next : int
    #exec_mode : Any

class IF_JUMP(CMD_DATA):    # only AND/OR if_jumps
    operation_type : LogicalFunctionType
    else_exit : int

def construct_data(test_if : If):

    my_array = analyse_condition_tree(test_if.condition)

    #for item in array:
    #    if 

def analyse_condition_tree(condition : BooleanFunction | SCRCommand, array : list = []):
    if type(condition) == BinaryLogicalFunction:
        array.append(condition.type)
        analyse_condition_tree(condition.expr_1, array)
        analyse_condition_tree(condition.expr_2, array)
    elif type(condition) == UnaryLogicalFunction:
        array.append(condition.type)
        analyse_condition_tree(condition.expr_1, array)
    elif type(condition) == ComparisonOperator:
        array.append(condition)
    elif type(condition) == SCRCommand:
        array.append(condition)
    return array


def main():
    test_if = If()
    
    # condition

    test_if.condition = BinaryLogicalFunction(LogicalFunctionType.AND)

    test_if.condition.expr_1 = BinaryLogicalFunction(LogicalFunctionType.AND)

    test_if.condition.expr_1.expr_1 = BinaryLogicalFunction(LogicalFunctionType.AND)

    test_if.condition.expr_1.expr_1.expr_1 = UnaryLogicalFunction(LogicalFunctionType.NOT)

    test_if.condition.expr_1.expr_1.expr_1.expr_1 = SCRCommand(SCRMiss2_CMD.SCRCMD_CARBOMB_ACTIVE, SCRCommandType.BOOLEAN, SCROneParam("my_car"))
    
    test_if.condition.expr_1.expr_1.expr_2 = ComparisonOperator(ComparisonOperatorType.S_EQUAL_I, SCRCounter("c1"), Int(5))

    test_if.condition.expr_1.expr_2 = UnaryLogicalFunction(LogicalFunctionType.NOT)

    test_if.condition.expr_1.expr_2.expr_1 = ComparisonOperator(ComparisonOperatorType.S_EQUAL_S, SCRCounter("c2"), SCRCounter("c3"))
    
    test_if.condition.expr_2 = ComparisonOperator(ComparisonOperatorType.S_LESS_I, SCRCounter("c5"), Int(2))

    # "true" body
    c1 = SCRCommand(SCRMiss2_CMD.SCRCMD_CHANGE_CAR_LOCK, SCRCommandType.EXECUTION, SCRTwoParams("my_car", "LOCKED"))
    test_if.body_true = StatementSequence([c1, c1])

    # "else" body
    c2 = SCRCommand(SCRMiss2_CMD.SCRCMD_CHANGE_CAR_LOCK, SCRCommandType.EXECUTION, SCRTwoParams("my_car", "UNLOCKED"))
    test_if.body_else = StatementSequence([c2])


    

    precompiled_array = construct_data(test_if)

    #for item in my_array:
    #    print(item)
    #    print("")
    

if __name__ == "__main__":
    main()