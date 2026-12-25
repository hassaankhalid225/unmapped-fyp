"""Tests must not see models trained on this machine: results would depend on what is installed."""

import os
import tempfile

# read by unmapped_ml.paths at import, so it has to be set before any test module loads
os.environ["UNMAPPED_ML_ARTIFACTS"] = tempfile.mkdtemp(prefix="unmapped-artifacts-")
