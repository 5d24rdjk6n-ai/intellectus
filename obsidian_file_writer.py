from pathlib import Path
from datetime import datetime
import os
import dotenv

# Load environment variables
dotenv.load_dotenv()

# Resolve vault directory relative to this Python file
BASE_DIR = Path(__file__).resolve().parent

VAULT_DIR = (BASE_DIR / os.environ["VAULT_DIR"]).resolve()

def save_to_obsidian(document_name, directory, data):
    if not document_name:
        document_name = f"{datetime.now():%Y-%m-%d %H%M%S}"
    else:
        if not directory:
            directory = f"miscellaneous"
        else:
            path = VAULT_DIR / directory / f"{document_name}.md"
            #create the modules directory
            path.parent.mkdir(parents=True, exist_ok=True)
            #write the file to obsidian
            path.write_text(data, encoding="utf-8")
            return path
    return False