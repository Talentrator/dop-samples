(* The conveyor: two push buttons, a jam sensor and a motor. *)
CONFIGURATION Conveyor
  VAR_GLOBAL
    Start_PB  AT %IX0.0 : BOOL;   (* start button, 1 while it is pressed *)
    Stop_OK   AT %IX0.1 : BOOL;   (* stop button, wired normally closed: 0 while it is pressed, or if its wire breaks *)
    Jam       AT %IX0.2 : BOOL;   (* jam sensor, 1 while the belt is blocked *)
    Motor_Run AT %QX0.0 : BOOL;   (* motor contactor, 1 = run *)
    Jam_Lamp  AT %QX0.1 : BOOL;   (* jam lamp, 1 = on *)
  END_VAR
  RESOURCE Cpu ON PLC
    TASK Cyclic(INTERVAL := T#10ms, PRIORITY := 1);
    PROGRAM Prg WITH Cyclic : Main;
  END_RESOURCE
END_CONFIGURATION
