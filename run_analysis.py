
import subprocess
import sys
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

print("=" * 55)
print("       ZIPPTO NIGHT OWL - ANALYSIS PIPELINE")
print("=" * 55)

# Analysis scripts to execute in order
scripts = [
    "src/data_cleaning.py",
    "src/data_analysis.py",
    "src/unit_economics.py",
    "src/experiment_analysis.py"
]

for script in scripts:

    script_path = BASE_DIR / script

    print(f"\nRunning: {script}")

    if not script_path.exists():
        print(f"ERROR: File not found: {script_path}")
        sys.exit(1)

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR
    )

    if result.returncode != 0:
        print(f"\nERROR: {script} failed.")
        sys.exit(result.returncode)

    print(f"Completed: {script}")

print("\n" + "=" * 55)
print("ALL ANALYSIS SCRIPTS COMPLETED")
print("=" * 55)
