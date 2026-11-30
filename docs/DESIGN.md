# Design notes

## Netlist format (one statement per line, # starts a comment)
INPUT a b cin
OUTPUT sum cout
XOR x1 a b          # TYPE output_wire input1 input2 ...
XOR sum x1 cin

Gate types: AND OR NOT NAND NOR XOR XNOR BUF
NOT/BUF take exactly 1 input; the rest take 2 or more.

## Data model
Gate(name, type, inputs)  - name is the output wire it drives
Circuit(inputs, outputs, gates)

## Pipeline
parse -> topological sort -> bit-parallel simulate -> compare with reference
-> report -> localize suspect gate

## Out of scope
Sequential logic, delays, 4-state logic (x/z), behavioral Verilog
