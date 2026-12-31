"""Nothing is remembered: the belt runs only while Start is held."""
import os

os.makedirs('/app/plc', exist_ok=True)
open('/app/plc/main.st', 'w').write(r'''(* Runs while Start is held and lights the lamp while the belt is blocked: nothing is remembered. *)
PROGRAM Main
  VAR_EXTERNAL
    Start_PB : BOOL; Stop_OK : BOOL; Jam : BOOL;
    Motor_Run : BOOL; Jam_Lamp : BOOL;
  END_VAR
  Motor_Run := Start_PB AND Stop_OK AND NOT Jam;
  Jam_Lamp := Jam;
END_PROGRAM
''')
