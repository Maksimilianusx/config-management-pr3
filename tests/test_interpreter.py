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

    def test_vectors(self):
        from fractions import Fraction
        vectors = [
            [83, 166, 249, 332, 415, 498, 581, 664, 747, 830],
            [0, 830, 83, 1660, 249, 4150, 332, 8300, 747, 83],
            [1, 2, 3, 4, 5, 6, 7, 8, 82, 84],
        ]
        for number, values in enumerate(vectors, 1):
            with self.subTest(number=number):
                machine = run_example(f"vector{number}.asm")
                self.assertEqual([machine.read(i) for i in range(100, 110)],
                                 values)
                self.assertEqual([machine.read(i) for i in range(200, 210)],
                                 [Fraction(value, 83) for value in values])
