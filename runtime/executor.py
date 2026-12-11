
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_program(code, program_path=None):
    if program_path is None:
        program_path = os.path.join(
            ROOT, "output", "generated", "program.py"
        )

    program_name = os.path.splitext(
        os.path.basename(program_path)
    )[0]

    data = os.path.join(
        ROOT, "output", "data", program_name
    )

    os.makedirs(os.path.dirname(program_path), exist_ok=True)
    os.makedirs(data, exist_ok=True)

    with open(program_path, "w", encoding="utf-8") as f:
        f.write(code)

    result = subprocess.run(
        [sys.executable, program_path],
        cwd=data,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=dict(os.environ, PYTHONUTF8="1")
    )

    return result.stdout + result.stderr
