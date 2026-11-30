from dataclasses import dataclass, field

GATE_TYPES = {"AND", "OR", "NOT", "NAND", "NOR", "XOR", "XNOR", "BUF"}
SINGLE_INPUT = {"NOT", "BUF"}


@dataclass
class Gate:
    name: str          # output wire this gate drives
    type: str
    inputs: list


@dataclass
class Circuit:
    inputs: list
    outputs: list
    gates: list = field(default_factory=list)
