"""Tests for UVM memory and execution."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.assembler import assemble, parse_program
from src.interpreter import Machine, decode_instruction

ROOT = Path(__file__).resolve().parents[1]


def run_example(name):
    """Assemble and execute an example from disk."""
    source = (ROOT / "examples" / name).read_text()
    machine = Machine()
    machine.run(assemble(parse_program(source)))
    return machine


class InterpreterTests(unittest.TestCase):
    """Validate memory access, instruction decoding and CSV dumps."""

    def test_copy(self):
        machine = run_example("copy.asm")
        self.assertEqual([machine.read(i) for i in range(200, 204)],
                         [12, 34, 56, 78])
        self.assertEqual([machine.read(i) for i in range(100, 104)],
                         [12, 34, 56, 78])

    def test_dump(self):
        machine = run_example("copy.asm")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "dump.csv"
            machine.dump(path, 200, 203)
            with path.open(newline="") as file:
                rows = list(csv.reader(file))
        self.assertEqual(rows[0], ["address", "value"])
        self.assertEqual(rows[1:], [["200", "12"], ["201", "34"],
                                    ["202", "56"], ["203", "78"]])

    def test_decode(self):
        self.assertEqual(decode_instruction(bytes.fromhex("4D 40"), 0),
                         ((13, 1, 8), 2))
        with self.assertRaises(ValueError):
            decode_instruction(bytes.fromhex("AD"), 0)

    def test_division(self):
        from fractions import Fraction
        machine = run_example("division.asm")
        self.assertEqual(machine.read(200), 3)
        self.assertEqual(machine.read(201), Fraction(5, 83))

    def test_zero_division(self):
        machine = Machine()
        code = assemble(parse_program("LOAD 10, 0\nDIV 100, 0"))
        with self.assertRaises(ZeroDivisionError):
            machine.run(code)
