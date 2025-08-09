.SILENT: install compile compile-to run run-old test clean help

# Setup
install:
	pip install -r requirements.txt

# Compilation
compile:
	python3 compiler.py simple-print.c compile-only

compile-to:
	python3 compiler.py simple-print.c $(file)

# Execution
run-old: 
	python3 compiler.py simple-print.c | python3 assembler.py --run

run: 
	python3 compiler.py simple-print.c | python3 assembler5.py --run

# Testing
test:
	python3 compiler.py simple-print.c > test_output.pyasm
	python3 assembler5.py --run test_output.pyasm

# Cleanup
clean:
	rm -f *.pyasm *.pyc
	rm -rf __pycache__/ sly/__pycache__/

# Help
help:
	@echo "Ç Compiler Commands:"
	@echo "  make install    - Install Python dependencies"
	@echo "  make compile    - Compile to bytecode only"
	@echo "  make run        - Compile and run (recommended)"
	@echo "  make run-old    - Compile and run with basic assembler"
	@echo "  make test       - Test compilation and execution"
	@echo "  make clean      - Remove generated files"