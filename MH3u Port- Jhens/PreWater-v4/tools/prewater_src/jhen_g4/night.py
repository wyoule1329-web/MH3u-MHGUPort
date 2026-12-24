"""Run the Great Desert Night package step in the shared siege build."""
from pathlib import Path
import runpy


if __name__ == "__main__":
    here = Path(__file__).resolve()
    # The controller copies the map builder beside this runner in the private workspace.
    builder = here.with_name("build_great_desert_night.py")
    if not builder.is_file():
        builder = here.parents[3] / "maps/3u/great_desert_night/tools" / builder.name
    runpy.run_path(str(builder), run_name="__main__")
