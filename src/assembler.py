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


OPCODES = {spec[0]: spec[1:] for spec in SPECS.values()}


def encode_instruction(fields):
    """Pack instruction fields into little-endian bytes."""
    a, b, c = fields
    b_width, _, size = OPCODES[a]
    word = a | (b << 6) | (c << (6 + b_width))
    return word.to_bytes(size, "little")


def assemble(program):
    """Encode all intermediate instructions."""
    return b"".join(map(encode_instruction, program))


def main():
    """Assemble source and optionally print instruction bytes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    try:
        program = parse_program(args.source.read_text(encoding="utf-8-sig"))
        binary = assemble(program)
        args.output.write_bytes(binary)
        print(f"Binary size: {len(binary)} bytes")
        if args.test:
            for fields in program:
                print(", ".join(f"0x{byte:02X}" for byte in
                                encode_instruction(fields)))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
