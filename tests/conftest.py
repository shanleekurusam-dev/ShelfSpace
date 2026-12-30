import os
import tempfile
from pathlib import Path

# Create a separate database for testing
TEST_DB = Path(tempfile.gettempdir()) / "shelfspace_test.db"

# Remove the previous test database
if TEST_DB.exists():
    TEST_DB.unlink()

# Tell main.py to use the test database
os.environ["SHELFSPACE_DB"] = str(TEST_DB)