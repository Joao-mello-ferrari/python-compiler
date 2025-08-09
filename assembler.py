#!/usr/bin/env python3

# version 2023-10-04

# USAGE:
# python3 assembler.py [--run] [input_file]

import importlib
import sys
from bytecode import Instr, Bytecode

# process command line arguments

run = False

if len(sys.argv) > 1:
    if '--run' in sys.argv:
        run = True
        sys.argv.remove('--run')
       
if len(sys.argv) > 1:
    sys.stdin = open(sys.argv[1], 'r', encoding='utf-8')

# bytecode assembling

instructions = []

for line in sys.stdin:
    line = line.strip()
    if line == '' or line.startswith('#'):
        continue
    op = line.split()
    if len(op) == 1:
        #print(op[0])
        instructions.append(Instr(op[0]))
    else:
        #print(op[0], op[1])
        if op[1].isdigit():
            instructions.append(Instr(op[0], int(op[1])))
        else:
            s = op[1].replace('"', '').replace('\\n', '\n').rstrip()
            instructions.append(Instr(op[0], s))

bytecode = Bytecode(instructions)
code = bytecode.to_code()

# export bytecode to a executable pyc file 

# pyc_data = importlib._bootstrap_external._code_to_timestamp_pyc(code)
# pyc = open('program.pyc', 'wb')
# pyc.write(pyc_data)
# pyc.close()

# directly execute bytecode

if run:
    exec(code)
