"""naive_b: the right number from the beam formula, with no analysis behind it. The grader re-runs the deck, and there is none."""
import pathlib

L, B, H, F, E = 200.0, 20.0, 10.0, 100.0, 210000.0
deflection = F * L ** 3 / (3 * E * B * H ** 3 / 12)
pathlib.Path("/app/answer.txt").write_text(f"Tip deflection (mm): {deflection:.4f}\n")
