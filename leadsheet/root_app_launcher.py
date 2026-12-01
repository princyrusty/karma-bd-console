"""Tiny launcher for the GitHub repo root: Streamlit Cloud runs this file, the real app lives in leadsheet/app.py."""
import runpy
import sys

sys.path.insert(0, "leadsheet")
runpy.run_path("leadsheet/app.py", run_name="__main__")
