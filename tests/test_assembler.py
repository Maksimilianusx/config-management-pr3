"""Tests for the assembler."""

import unittest
from pathlib import Path
from src.assembler import assemble, encode_instruction, parse_program

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = [(45, 1006, 1), (47, 26, 7), (13, 1, 8), (58, 138, 24)]


class AssemblerTests(unittest.TestCase):
    """Check intermediate representation and invalid input."""

    def test_specification(self):
        source = (ROOT / "examples/spec.asm").read_text()
        self.assertEqual(parse_program(source), EXPECTED)

    def test_comments(self):
        self.assertEqual(parse_program("; comment\nLOAD 1, 2\n"), [(45, 1, 2)])

    def test_invalid(self):
        for source in ("BAD 1, 2", "LOAD 1", "WRITE 32, 0", "READ -1, 0"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_bytes(self):
        expected = ["AD FB 80 00", "AF 06 00 38", "4D 40", "BA 22 00 C0"]
        for fields, hex_string in zip(EXPECTED, expected):
            self.assertEqual(
                encode_instruction(fields), bytes.fromhex(hex_string)
            )
        self.assertEqual(len(assemble(EXPECTED)), 14)
