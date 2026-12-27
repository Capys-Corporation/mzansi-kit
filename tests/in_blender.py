"""The tests that need Blender's own maths library, run inside Blender.

    blender -b --factory-startup --python-exit-code 1 -P tests/in_blender.py
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(["test_flesh", "test_letters", "test_mesh", "test_poses"]))
if not result.wasSuccessful() or not result.testsRun:
    sys.exit(1)
