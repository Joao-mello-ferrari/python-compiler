.SILENT: compile compile-to run run-old

compile:
	python3 compiler.py simple-print.c compile-only

compile-to:
	python3 compiler.py simple-print.c $(file)

run-old: 
	python3 compiler.py simple-print.c | python3 assembler.py --run

run: 
	python3 compiler.py simple-print.c | python3 assembler5.py --run