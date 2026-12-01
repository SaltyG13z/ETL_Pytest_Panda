import sys
import os

import pytest

# Add project root to Python path
@pytest.fixture(autouse=True)
def add_project_root_to_path():
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

print(sys.path)