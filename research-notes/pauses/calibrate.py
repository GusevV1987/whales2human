"""Run the synthetic calibration and write its aggregate result.

No field recordings are read.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import run_calibration


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("calibration.json")
    result = run_calibration()
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print("calibration", "pass" if result["pass"] else "fail")
    for check in result["checks"]:
        print(f"  {check['name']}: {'ok' if check['ok'] else 'FAIL'}")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
