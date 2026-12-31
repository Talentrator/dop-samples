"""The textbook seal-in rung reads Start as a level: a held button restarts the belt after a stop, a jam or a power failure."""
import os

os.makedirs('/app/plc', exist_ok=True)
open('/app/plc/main.st', 'w').write(r'''(* The textbook seal-in rung: Start is read as a level. *)
PROGRAM Main
  VAR_EXTERNAL
    Start_PB : BOOL; Stop_OK : BOOL; Jam : BOOL;
    Motor_Run : BOOL; Jam_Lamp : BOOL;
  END_VAR
  Motor_Run := (Start_PB OR Motor_Run) AND Stop_OK AND NOT Jam;
  IF Jam THEN
    Jam_Lamp := TRUE;
  ELSIF Start_PB THEN
    Jam_Lamp := FALSE;
  END_IF;
END_PROGRAM
''')
