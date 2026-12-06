"""Local end-to-end smoke for the optional warm 8B planner and InstructIR."""
from __future__ import annotations

import numpy as np

from kernelft.application.reconstruction_pipeline import execute_plan
from kernelft.infrastructure.instructir import InstructIRFiles, InstructIRRuntime
from kernelft.infrastructure.reconstruction_planner import PlannerFiles, QwenPlanner


def main() -> None:
    planner = QwenPlanner(PlannerFiles.bundled(), threads=6)
    try:
        prompt = "Remove noise and increase the lighting."
        plan, planning_s = planner.plan(prompt)
        runtime = InstructIRRuntime(InstructIRFiles.bundled(), threads=6)
        image = np.full((64, 64, 3), 80, dtype=np.uint8)
        output, steps = execute_plan(runtime, image, plan)
        print({"plan": plan, "planning_s": round(planning_s, 3),
               "steps": steps, "shape": output.shape,
               "mean_change": float(np.abs(output.astype(int) - image).mean())})
        x2_plan, x2_planning_s = planner.plan("Remove noise and upscale this picture by 2x.")
        x2_output, x2_steps = execute_plan(runtime, image, x2_plan)
        print({"x2_plan": x2_plan, "warm_planning_s": round(x2_planning_s, 3),
               "x2_steps": x2_steps, "x2_shape": x2_output.shape})
    finally:
        planner.close()


if __name__ == "__main__":
    main()
