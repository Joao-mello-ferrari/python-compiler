.SILENT: compile run

compile:
	python3 compiler.py simple-print.c

run: 
	python3 compiler.py simple-print.c | python3 assembler.py --run