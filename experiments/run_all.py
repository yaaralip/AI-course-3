"""Run every experiment in sequence (mock by default; set MOCK_MODE=false for live)."""
from __future__ import annotations

import exp_01_detection_accuracy as e1  # type: ignore
import exp_02_boundary_cases as e2  # type: ignore
import exp_03_action_distribution as e3  # type: ignore


def main() -> None:
    e1.main()
    e2.main()
    e3.main()
    print("\nAll experiments complete. Artifacts in output/.\n")


if __name__ == "__main__":
    main()
