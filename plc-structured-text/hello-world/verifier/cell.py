"""The conveyor, as the program sees it. It moves the belt and does not judge the program.

A scenario lists when each button is pressed and when the belt is blocked, in seconds:
  {"duration_s": 5, "start": [[1.0, 1.3]], "stop": [[3.0, 3.3]], "jam": [], "power_loss": [{"at_s": 2, "for_s": 1}]}
"""
from plcsim.cell import CellBase, Ramp


class Cell(CellBase):
    JUDGED = False

    def __init__(self, scenario, dt_ms):
        super().__init__(scenario, dt_ms)
        self.belt = Ramp(full=300.0, ramp_ms=400)       # mm/s, and the time to get there
        self.moved = 0.0                                # mm since the start
        self.out = {"Motor_Run": False, "Jam_Lamp": False}

    def on(self, what, t):
        return any(a * 1000 <= t < b * 1000 for a, b in self.sc.get(what, []))

    def sense(self, t):
        self.seen = {"Start_PB": self.on("start", t), "Stop_OK": not self.on("stop", t), "Jam": self.on("jam", t)}
        return self.seen

    def actuate(self, t, out, powered):
        self.out = out
        self.powered = powered

    def advance(self, t, dt):
        self.moved += self.belt.step(self.out["Motor_Run"], dt)

    def state(self):
        return {"belt_mm_s": round(self.belt.v), "belt_mm": round(self.moved, 1)}
