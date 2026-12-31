import os
from importlib.metadata import PackageNotFoundError, version

try:
    VERSION = version("autohunt")
except PackageNotFoundError:
    VERSION = "0.0.0+local"

# Testing override — e.g. _AH_TEST_VERSION=1.0.0 to simulate an outdated install
VERSION = os.environ.get("_AH_TEST_VERSION", VERSION)
