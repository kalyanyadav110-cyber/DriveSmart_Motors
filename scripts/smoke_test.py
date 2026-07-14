"""Quick local smoke test for the DriveSmart app data layer."""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


import pandas as pd  # noqa: E402

import database  # noqa: E402
import use_cases  # noqa: E402


def main() -> None:
    ok, version = database.test_connection()
    assert ok, version

    assert pd.get_option("future.infer_string") is False
    assert pd.get_option("mode.string_storage") == "python"

    checks = [
        use_cases.list_available_cars,
        use_cases.list_all_cars,
        use_cases.list_customers,
        use_cases.list_staff,
    ]

    for _ in range(20):
        for check in checks:
            df = check()
            assert not df.empty

    print("Smoke test passed")


if __name__ == "__main__":
    main()