"""Interpreter for UVM variant 28 with separate code and data memory."""

import argparse
import csv
from fractions import Fraction
from pathlib import Path

from src.assembler import OPCODES, SPECS

OPCODE_WIDTH = 6
OPCODE_MASK = (1 << OPCODE_WIDTH) - 1
REGISTER_COUNT = 32
MEMORY_SIZE = 1 << 21
LOAD, READ, WRITE, DIV = (spec[0] for spec in SPECS.values())


def decode_instruction(code, pc):
    """Decode one instruction at a byte address and return its next PC."""
    opcode = code[pc] & OPCODE_MASK
    if opcode not in OPCODES:
        raise ValueError(f"Unknown opcode {opcode} at {pc}")
    b_width, c_width, size = OPCODES[opcode]
    end = pc + size
    if end > len(code):
        raise ValueError(f"Truncated instruction at {pc}")
    word = int.from_bytes(code[pc:end], "little")
    b = (word >> OPCODE_WIDTH) & ((1 << b_width) - 1)
    c = (word >> (OPCODE_WIDTH + b_width)) & ((1 << c_width) - 1)
    return (opcode, b, c), end


class Machine:
    """Run instructions over 32 registers and sparse zero-filled memory."""

    def __init__(self):
        self.registers = [0] * REGISTER_COUNT
        self.memory = {}

    def read(self, address):
        """Read a validated data address; uninitialized cells contain zero."""
        self.validate_address(address)
        return self.memory.get(address, 0)

    def write(self, address, value):
        """Write a value to data memory."""
        self.validate_address(address)
        self.memory[address] = value

    @staticmethod
    def validate_address(address):
        """Check that an address is in the 21-bit data address space."""
        if not isinstance(address, int) or not 0 <= address < MEMORY_SIZE:
            raise ValueError(f"Invalid memory address: {address}")

    def execute(self, fields):
        """Execute a decoded memory or division instruction."""
        opcode, b, c = fields
        if opcode == LOAD:
            self.registers[c] = b
        elif opcode == READ:
            self.registers[c] = self.read(b)
        elif opcode == WRITE:
            self.write(self.registers[c], self.registers[b])
        elif opcode == DIV:
            self.registers[c] = Fraction(self.registers[c]) / self.read(b)
        else:
            raise ValueError(f"Unsupported operation: {opcode}")

    def run(self, code):
        """Fetch, decode and execute until the binary program ends."""
        pc = 0
        while pc < len(code):
            fields, pc = decode_instruction(code, pc)
            self.execute(fields)

    def dump(self, path, start, end):
        """Write an inclusive address range as address,value CSV."""
        self.validate_address(start)
        self.validate_address(end)
        if start > end:
            raise ValueError("Invalid dump range")
        with path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(("address", "value"))
            for address in range(start, end + 1):
                value = self.read(address)
                writer.writerow((address, value))


def main():
    """Read a binary program, execute it and save the selected memory range."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("dump", type=Path)
    parser.add_argument("start", type=int)
    parser.add_argument("end", type=int)
    args = parser.parse_args()
    try:
        machine = Machine()
        machine.run(args.binary.read_bytes())
        machine.dump(args.dump, args.start, args.end)
    except (OSError, ValueError, ZeroDivisionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
