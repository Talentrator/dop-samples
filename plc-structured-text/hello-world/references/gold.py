"""A latch set by the edge of Start; stopping is written last, so it wins."""
import os

os.makedirs('/app/plc', exist_ok=True)
open('/app/plc/main.st', 'w').write(r'''(* Start latches the motor, Stop and a jam release it. A press is the edge, not the level. *)
PROGRAM Main
  VAR_EXTERNAL
    Start_PB : BOOL; Stop_OK : BOOL; Jam : BOOL;
    Motor_Run : BOOL; Jam_Lamp : BOOL;
  END_VAR
  VAR
    held : BOOL := TRUE;    (* Start in the last scan; TRUE at power-up, so a button held then is not a press *)
    pressed : BOOL;
  END_VAR
  pressed := Start_PB AND NOT held;
  held := Start_PB;

  IF pressed THEN
    Motor_Run := TRUE;
    Jam_Lamp := FALSE;
  END_IF;
  IF Jam THEN
    Jam_Lamp := TRUE;
  END_IF;
  IF Jam OR NOT Stop_OK THEN   (* last, so that stopping wins *)
    Motor_Run := FALSE;
  END_IF;
END_PROGRAM
''')
