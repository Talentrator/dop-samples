PROGRAM Main
  VAR_EXTERNAL
    Switch_On : BOOL; Count_In : INT; Lamp : BOOL; Count_Out : DINT;
  END_VAR
  VAR
    blink : TON;
    edge : R_TRIG;
    n : DINT;
  END_VAR
  blink(IN := Switch_On AND NOT blink.Q, PT := T#100ms);
  IF blink.Q THEN Lamp := NOT Lamp; END_IF;
  IF NOT Switch_On THEN Lamp := FALSE; END_IF;
  edge(CLK := Lamp);
  IF edge.Q THEN n := n + 1; END_IF;
  Count_Out := n * 1000 + Count_In;
END_PROGRAM
