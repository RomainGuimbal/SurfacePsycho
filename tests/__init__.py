"""Test package.

The folder is a package because VS Code's Python extension discovers tests with
the workspace root as top level directory (it overrides -t with the project
root), and unittest refuses a start directory that is not importable from there.
It also lets a test import its neighbour whichever way it was started, see the
sp_test_env import in blend_operator_test.py.
"""
