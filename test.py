from SCRStructs import *
from SCRTokenizer import Tokenizer

# AST for code
CODE = """
PLAYER_PED player1 = (25.5, 25.5, 2.0) 0 0

CHAR_DATA c

COUNTER flag = 37

LEVELSTART

c	 = CREATE_CHAR (47.50, 178.50, 2.00) 13 90 CRIMINAL END

CLEAR_WANTED_LEVEL (c)

WHILE (flag = 37)
   IF ( ( HAS_CHARACTER_DIED (c) ) OR ( IS_CHARACTER_IN_MODEL (player1, TANK) ) )
      SET flag = 1
   ENDIF
ENDWHILE

EXPLODE_LARGE (player1)

LEVELEND
"""

# "11 01 00 00 9C F3 19 00" = ??
"01 00 05 00 02 00 01 00 00 00 00 00 00 60 06 00 00 60 06 00 00 80 00 00 00 00 00 00"
"02 00 06 00 03 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00"
"03 00 15 00 04 00 01 00 25 00 00 00"
"04 00 3B 00 05 00 00 00"   # LEVELSTART
"05 00 2A 00 06 00 00 00 02 00 00 00 00 E0 0B 00 00 A0 2C 00 00 80 00 00 5A 00 0D 00 12 00 00 00" # CREATE_CHAR
"06 00 A3 00 07 00 00 00 02 00 00 00"   # SCRCMD_CLEAR_WANTED_LEVEL

"07 00 5E 00 0E 00 00 00 03 00 25 00"   # S_EQUAL_I  -> 0E 00

"08 00 7F 00 0A 00 00 00 02 00 00 00"   # SCRCMD_HAS_CHAR_DIED
"09 00 7A 00 0D 00 00 00 01 00 36 00"   # SCRCMD_IS_CHAR_IN_MODEL

"0A 00 62 00 09 00 00 00 01 00 0D 00"   # SCRCMD_IF_JUMP: OR.  09 00 or else 0D 00
"0B 00 54 01 11 00 00 00 03 00 01 00"   # SCRCMD_SET_COUNTER_INT = 1

# ENDIF
"0D 00 62 00 0B 00 00 00 00 00 11 00"  # SCRCMD_IF_JUMP: FINAL.  0B 00 or else 11 00

# ENDWHILE
"0E 00 62 00 08 00 00 00 00 00 12 00"  # SCRCMD_IF_JUMP: FINAL.  08 00 or else 12 00
"11 00 4D 00 07 00 00 00 0E 00 00 00"  # SCRCMD_GOTO: 07 00




"12 00 8E 01 13 00 00 00 01 00 00 00"  # SCRCMD_EXPLODE_LARGE1
"13 00 3C 00 FF FF"       # LEVELEND


decimal_1 = Decimal("25.5")
decimal_2 = Decimal("2.0")

def main():
    main_thread = StatementSequence()
    main_thread.add(SCRCommand(SCRMiss2_CMD.SCRCMD_PLAYER_PED, 
                               SCRCommandType.DECLARATION, 
                               PlayerPed("player1", SCRVec3D_F(decimal_1, decimal_1, decimal_2), 0, 0)
                               ))

    # ...

    # Found "While"
    while_body = StatementSequence()

    main_thread.add(While())

def main2():
    list_of_tokens = list(Tokenizer(CODE))


if __name__ == "__main__":
    #main()
    main2()
