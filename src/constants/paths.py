from pathlib import Path

PROJECT_FOLDER = Path(__file__).parent.parent.parent  # currentfile.constants.src.projectfolder

RESOURCES_FOLDER = PROJECT_FOLDER / "resources"
RESOURCES_FOLDER.mkdir(exist_ok=True)

GENERATED_FOLDER = PROJECT_FOLDER / "generated"
GENERATED_FOLDER.mkdir(exist_ok=True)
