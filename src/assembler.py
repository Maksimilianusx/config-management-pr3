"""Assembler for UVM variant 28."""

import argparse
from pathlib import Path

SPECS = {
    "LOAD": (45, 17, 5, 4),
    "READ": (47, 21, 5, 4),
    "WRITE": (13, 5, 5, 2),
    "DIV": (58, 21, 5, 4),
}

OPERAND_COUNT = 2


def parse_line(line):
    """Convert one mnemonic and two operands into A, B, C fields."""
    mnemonic, *args = line.replace(",", " ").split()
    mnemonic = mnemonic.upper()
    if mnemonic not in SPECS or len(args) != OPERAND_COUNT:
        raise ValueError(f"Invalid instruction: {line}")
    opcode, b_width, c_width, _ = SPECS[mnemonic]
    b, c = map(int, args)
    if not (0 <= b < (1 << b_width) and 0 <= c < (1 << c_width)):
        raise ValueError(f"Operand out of range: {line}")
    return opcode, b, c


def parse_program(source):
    """Parse source lines, ignoring blank lines and semicolon comments."""
    lines = (line.split(";", 1)[0].strip() for line in source.splitlines())
    return [parse_line(line) for line in lines if line]


def main():
    """Read source and print intermediate fields in test mode."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8-sig"))
        if args.test:
            for a, b, c in program:
                print(f"A={a}, B={b}, C={c}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
