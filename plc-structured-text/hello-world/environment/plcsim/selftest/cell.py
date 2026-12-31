from plcsim.cell import CellBase


class Cell(CellBase):
    def __init__(self, scenario, dt_ms):
        super().__init__(scenario, dt_ms)
        self.lamp_on = []
        self.count = 0
        self.last = None

    def sense(self, t):
        return {"Switch_On": t >= 50, "Count_In": 7}

    def actuate(self, t, out, powered):
        if out["Lamp"] and not self.lamp_on or (self.lamp_on and out["Lamp"] != self.lamp_on[-1][1]):
            self.lamp_on.append((t, out["Lamp"]))
        self.last = out

    def advance(self, t, dt):
        pass

    def verdict(self):
        ons = [t for t, v in self.lamp_on if v]
        ok = ons == [150, 390, 630, 870] and self.last["Count_Out"] == 4 * 1000 + 7
        return {"task_success": ok, "violations": [], "failures": [] if ok else [f"lamp on at {ons[:5]}, count {self.last}"]}
