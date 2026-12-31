(* plcsim self-test cell: one lamp that the program blinks while a switch is on. *)
CONFIGURATION SelfTest
  VAR_GLOBAL
    Switch_On  AT %IX0.0 : BOOL;
    Count_In   AT %IW2   : INT;
    Lamp       AT %QX0.0 : BOOL;
    Count_Out  AT %QD4   : DINT;
  END_VAR
  RESOURCE Cpu ON PLC
    TASK Cyclic(INTERVAL := T#10ms, PRIORITY := 1);
    PROGRAM Prg WITH Cyclic : Main;
  END_RESOURCE
END_CONFIGURATION
