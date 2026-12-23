import os
from compilation_engine import CompilationEngine

folder = "Seven"      # change this to the test folder you want to compile
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), folder)

for name in os.listdir(path):
    if name.endswith(".jack"):
        src = os.path.join(path, name)
        engine = CompilationEngine(src, src.replace(".jack", ".vm"))
        engine.compileClass()
        engine.vm.close()