#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0

import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
CAMERA_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools/extract-utils"))
sys.path.insert(0, str(CAMERA_DIR))

from extract_utils.file import File
from extract_utils.fixups_blob import BlobFixupCtx

spec = importlib.util.spec_from_file_location(
    "camera_extract_files", CAMERA_DIR / "extract-files.py"
)
extract_files = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extract_files)


class CameraBlobFixupTest(unittest.TestCase):
    def test_libntcam_client_loads_gui_compatibility_shim(self):
        source = CAMERA_DIR / "proprietary/system_ext/lib64/libntcam_client.so"
        source_hash = hashlib.sha256(source.read_bytes()).digest()
        fixup = extract_files.blob_fixups["system_ext/lib64/libntcam_client.so"]
        with tempfile.TemporaryDirectory() as temp_dir:
            patched = Path(temp_dir) / source.name
            self.assertNotEqual(source.resolve(), patched.resolve())
            shutil.copyfile(source, patched)
            file = File("system_ext/lib64/libntcam_client.so")
            context = BlobFixupCtx(str(CAMERA_DIR))

            fixup.run(context, file, str(patched))
            fixup.run(context, file, str(patched))

            dynamic = subprocess.check_output(["readelf", "-d", str(patched)], text=True)
            self.assertEqual(dynamic.count("Shared library: [libgui_shim.so]"), 1)
            self.assertEqual(hashlib.sha256(source.read_bytes()).digest(), source_hash)


if __name__ == "__main__":
    unittest.main()
