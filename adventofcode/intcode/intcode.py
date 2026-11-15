import logging
import os
from enum import Enum

loglevel = (os.getenv("LOGLEVEL") or "WARN").upper()
logging.basicConfig(format="%(levelname)s:%(message)s", level=loglevel)


def get_nth_digit(n, number):
    "Returns the nth digit of the input number"
    return number // 10 ** n % 10


class Operation(Enum):
    ADDITION = 1  # Add the first two arguments and stores the result in the third argument.
    MULTIPLICATION = 2  # Like 1, but for multiplication
    INPUT = 3 # Take a single integer as input, store it in the first argument
    OUTPUT = 4  # Output the first argument
    JMP_IF_TRUE = 5  # If arg1 is non-zero, set the instruction pointer to arg2
    JMP_IF_FALSE = 6  # If arg1 is zero, set the instruction pointer to arg2
    LESS_THAN = 7  # If arg1 is less than arg2, store 1 in arg3, otherwise store 0
    EQUALS = 8  # Like 7, but for equality
    BASE = 9  # Adjusts the relative base by arg1
    TERMINATION = 99  # Halts the program


class Mode(Enum):
    POSITION = 0  # The parameter is the address of a cell to be read or written.
    IMMEDIATE = 1 # The parameter is the value read. (This mode is never used for writing.)
    RELATIVE = 2  # The parameter is added to the relative base register to obtain the address of the cell to be read or written.


class Instruction:
    logger = logging.getLogger("Instruction")

    def __init__(self, memory, ip, base):
        self.ip = ip
        self.memory = memory
        self.opcode = memory[ip]
        # A B C D E
        # 0 1 1 0 3
        # A B C modes, DE opcode
        self.operation = Operation(self.opcode % 100)
        self.modes = [Mode(get_nth_digit(n, self.opcode)) for n in range(2, 5)]
        self.handler_name = f"handle_{self.operation.name.lower()}"
        self.handler = getattr(self, self.handler_name, self.handle_unknown)
        self.input = None
        self.output = None
        self.halted = False
        self.base = base

    def __repr__(self):
        return f"[{self.opcode}] Instruction({self.operation}, {self.modes})"

    def handle(self):
        return self.handler()

    def handle_addition(self):
        first, second = self._get_parameters()
        self.logger.debug(f"ADD {first} {second}")
        result = first + second
        address = self._get_write_addr(3)
        self.logger.debug(f"{address}")
        self._write(address, result)
        self.ip += 4
        return self.ip

    def handle_multiplication(self):
        first, second = self._get_parameters()
        self.logger.debug(f"MUL {first} {second}")
        result = first * second
        address = self._get_write_addr(3)
        self._write(address, result)
        self.ip += 4
        return self.ip

    def handle_input(self):
        address = self._get_write_addr(1)
        self._write(address, self.input)
        self.logger.debug(f"INP {address} {self.input}")
        self.ip += 2
        return self.ip

    def handle_output(self):
        self.output = self._get_value(1)
        self.logger.debug(f"OUT {self.output}")
        self.ip += 2
        return self.ip

    def handle_jmp_if_true(self):
        first, second = self._get_parameters()
        self.logger.debug(f"JMPT {first} {second} {first != 0}")
        return second if first != 0 else self.ip + 3

    def handle_jmp_if_false(self):
        first, second = self._get_parameters()
        self.logger.debug(f"JMPF {first} {second}")
        return second if first == 0 else self.ip + 3

    def handle_less_than(self):
        first, second = self._get_parameters()
        self.logger.debug(f"LT {first} {second} {first < second}")
        address = self._get_write_addr(3)
        self._write(address, int(first < second))
        self.ip += 4
        return self.ip

    def handle_equals(self):
        first, second = self._get_parameters()
        self.logger.debug(f"EQ {first} {second}")
        address = self._get_write_addr(3)
        self._write(address, int(first == second))
        self.ip += 4
        return self.ip

    def handle_termination(self):
        self.logger.debug("HALT")
        self.halted = True
        return self.ip

    def handle_base(self):
        self.base += self._get_value(1)
        self.logger.debug(f"BASE {self.base}")
        self.ip += 2
        return self.ip

    def handle_unknown(self):
        raise ValueError(f"Unknown operation <{self.operation}> @ [{self.ip}]")

    def _read_memory(self, address):
        # Negative addresses are invalid
        if address < 0: raise ValueError(f"Negative address {address}")
        # Addresses beyond the memory size must be treated as 0, memort is like an infinite tape
        if address >= len(self.memory): return 0
        return self.memory[address]

    def _get_value(self, offset):
        value = self._read_memory(self.ip + offset)
        match self.modes[offset - 1]:
            case Mode.POSITION: address = value
            case Mode.IMMEDIATE: return value
            case Mode.RELATIVE: address = value + self.base
            case _: raise ValueError(f"Invalid mode: {self.modes[offset - 1]}")
        return self._read_memory(address)

    def _get_write_addr(self, offset):
        value = self._read_memory(self.ip + offset)
        match self.modes[offset - 1]:
            case Mode.POSITION: return value
            case Mode.RELATIVE: return value + self.base
            case _: raise ValueError(f"{self.modes[offset - 1]}")

    def _get_parameters(self):
        first = self._get_value(1)
        second = self._get_value(2)
        return first, second

    def _write(self, address, value):
        while address >= len(self.memory):
            self.memory += [0] * len(self.memory)
        self.memory[address] = value


class Interpreter:
    logger = logging.getLogger("Interpreter")
    def __init__(self, program, stdin=None):
        self.ip = 0
        self.stdin = stdin or []
        self.stdout = []
        self.memory = program[::]
        self.halted = False
        self.base = 0

    def __repr__(self):
        return f"Interpreter(ip={self.ip}, stdin={self.stdin}, stdout={self.stdout}, halted={self.halted})"

    def interpret(self, break_on_input=False, break_on_output=True):
        while not self.halted:
            # fetch next instruction
            instruction = Instruction(self.memory, self.ip, self.base)
            # pause if INP + break on input
            if instruction.operation == Operation.INPUT:
                if self.stdin == []:
                    if break_on_input: break
                    else: raise RuntimeError("No input available")
                else:
                    instruction.input = self.stdin.pop(0)
            # execute instruction
            self.ip = instruction.handle()
            self.base = instruction.base
            self.logger.debug(f"IP {self.ip}")
            if instruction.output is not None:
                self.stdout.append(instruction.output)
                if break_on_output:
                    break
            if instruction.halted:
                self.halted = True


def interpret_intcode(program, stdin=None):
    interpreter = Interpreter(program, stdin)
    interpreter.interpret(break_on_output=False)
    return interpreter
