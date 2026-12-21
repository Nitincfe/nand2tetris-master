from JackTokenizer import JackTokenizer 
from vm_writer import VMWriter
from symbol_table import SymbolTable


from JackTokenizer import (JackTokenizer, KEYWORD, SYMBOL,
                           IDENTIFIER, INT_CONST, STRING_CONST)

XML_ESCAPES = {"<": "&lt;", ">": "&gt;", '"': "&quot;", "&": "&amp;"}
OPS = {"+", "-", "*", "/", "&", "|", "<", ">", "="}

OP_COMMANDS = {
    "+": "add",
    "-": "sub",
    "&": "and",
    "|": "or",
    "<": "lt",
    ">": "gt",
    "=": "eq",
}

KIND_SEGMENTS = {
    "VAR": "local",
    "ARG": "argument",
    "FIELD": "this",
    "STATIC": "static",
}

def escape(text):
    result = ""
    for ch in text:
        result += XML_ESCAPES.get(ch, ch)
    return result


class CompilationEngine:

    def __init__(self, input_path, output_path):
        self.tokenizer = JackTokenizer(input_path)
        self.vm = VMWriter(output_path)
        self.tokenizer.advance()
        self.symbol_tab = SymbolTable()


    
    def _write_token(self):
        t = self.tokenizer.tokenType()

        if t == KEYWORD:
            tag, value = "keyword", self.tokenizer.keyWord().lower()
        elif t == SYMBOL:
            tag, value = "symbol", escape(self.tokenizer.symbol())
        elif t == IDENTIFIER:
            tag, value = "identifier", self.tokenizer.identifier()
        elif t == INT_CONST:
            tag, value = "integerConstant", self.tokenizer.intVal()
        else:
            tag, value = "stringConstant", escape(self.tokenizer.stringVal())

        self.out.write(f"<{tag}> {(value)} </{tag}>\n")

        if self.tokenizer.hasMoreTokens():
            self.tokenizer.advance()

    def compileClass(self):
        if self.tokenizer.keyWord() == "CLASS":
            self.tokenizer.advance()
            self.class_name = self.tokenizer.identifier()
            self.tokenizer.advance()
            self.tokenizer.advance()
        while (self.tokenizer.tokenType() == KEYWORD and self.tokenizer.keyWord() in ("STATIC", "FIELD")):
                    self.compileClassVarDec()
        while (self.tokenizer.tokenType() == KEYWORD and self.tokenizer.keyWord() in ("CONSTRUCTOR", "FUNCTION", "METHOD")):
                self.compileSubroutine()


    def compileClassVarDec(self):
        kind = self.tokenizer.keyWord()
        self.tokenizer.advance()

        if self.tokenizer.tokenType() == KEYWORD:
            var_type = self.tokenizer.keyWord().lower()
        else:
            var_type = self.tokenizer.identifier()
        self.tokenizer.advance()

        while True:
            name = self.tokenizer.identifier()
            self.symbol_tab.define(name, var_type, kind)
            self.tokenizer.advance()
            if self.tokenizer.symbol() == ",":
                self.tokenizer.advance()
            else:
                break
        self.tokenizer.advance()

    def compileSubroutine(self):
        first_var = self.tokenizer.keyWord().lower()
        self.tokenizer.advance()
        self.tokenizer.advance()
        self.subroutine_name = self.tokenizer.identifier()
        self.tokenizer.advance()

        self.symbol_tab.reset()
        if first_var == "method":
            self.symbol_tab.define("this", self.class_name, "ARG")
        self.tokenizer.advance()
        self.compileParameterList()
        self.tokenizer.advance()
        self.tokenizer.advance() 

        while self.tokenizer.tokenType() == KEYWORD and self.tokenizer.keyWord() == "VAR":
            self.compileVarDec()

        self.class_sub_name = f"{self.class_name}.{self.subroutine_name}"
        self.n_locals = self.symbol_tab.varCount("VAR")
        self.vm.writeFunction(self.class_sub_name, self.n_locals)

        if first_var == "method":
            self.vm.writePush("argument", 0)
            self.vm.writePop("pointer", 0)

        elif first_var == "constructor":
            n_vars = self.symbol_tab.varCount("FIELD")
            self.vm.writePush("constant",n_vars)
            self.vm.writeCall("Memory.alloc", 1)
            self.vm.writePop("pointer", 0)

        self.compileStatements()
        self.tokenizer.advance()


    def compileParameterList(self):
        while not(self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() == ")"):
            if self.tokenizer.tokenType() == KEYWORD:
                var_type = self.tokenizer.keyWord().lower()
            else:
                var_type = self.tokenizer.identifier()
            self.tokenizer.advance()
            name = self.tokenizer.identifier()
            self.tokenizer.advance()
            self.symbol_tab.define(name, var_type, "ARG")
            if self.tokenizer.symbol() == ",":
                self.tokenizer.advance()
                   
    def compileVarDec(self):
        self.tokenizer.advance()
        if self.tokenizer.tokenType() == KEYWORD:
            var_type = self.tokenizer.keyWord().lower()
        else:
            var_type = self.tokenizer.identifier()
        self.tokenizer.advance()

        name = self.tokenizer.identifier()
        self.symbol_tab.define(name, var_type, "VAR")
        self.tokenizer.advance()
        while self.tokenizer.symbol() == ",":
            self.tokenizer.advance()
            name = self.tokenizer.identifier()
            self.symbol_tab.define(name, var_type, "VAR")
            self.tokenizer.advance()
        self.tokenizer.advance()
               
    def compileStatements(self):
        while self.tokenizer.tokenType() == KEYWORD and self.tokenizer.keyWord() in ["LET", "IF", "WHILE", "DO", "RETURN"]:
            if self.tokenizer.keyWord() == "LET":
                self.compileLet()
            elif self.tokenizer.keyWord() == "IF":
                self.compileIf()
            elif self.tokenizer.keyWord() == "WHILE":
                self.compileWhile()
            elif self.tokenizer.keyWord() == "DO":
                self.compileDo()
            elif self.tokenizer.keyWord() == "RETURN":
                self.compileReturn()

    def compileReturn(self):
        self.tokenizer.advance()
        if (self.tokenizer.tokenType() == SYMBOL and  self.tokenizer.symbol() == ";"):
            self.vm.writePush("constant", 0)
            self.vm.writeReturn()
        else:
            self.compileExpression()
            self.vm.writeReturn()
        self.tokenizer.advance()


    def compileDo(self):
        self.out.write("<doStatement>\n")
        self._write_token()                     
        while not (self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() == "("):
            self._write_token()                  
        self._write_token()                       
        self.compileExpressionList()
        self._write_token()                    
        self._write_token()                      
        self.out.write("</doStatement>\n")

    def compileLet(self):
        self.out.write("<letStatement>\n")
        self._write_token()                           
        self._write_token()                           
        if self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() == "[":
            self._write_token()                       
            self.compileExpression()
            self._write_token()                       
        self._write_token()                          
        self.compileExpression()
        self._write_token()                          
        self.out.write("</letStatement>\n")

    def compileWhile(self):
        self.out.write("<whileStatement>\n")
        self._write_token()
        self._write_token()
        self.compileExpression()
        self._write_token()
        self._write_token()
        self.compileStatements()
        self._write_token()
        self.out.write("</whileStatement>\n")

    def compileIf(self):
        self.out.write("<ifStatement>\n")
        self._write_token()
        self._write_token()
        self.compileExpression()
        self._write_token()
        self._write_token()
        self.compileStatements()
        self._write_token()
        if self.tokenizer.tokenType() == KEYWORD and self.tokenizer.keyWord() == "ELSE":
            self._write_token()
            self._write_token()
            self.compileStatements()
            self._write_token()
        self.out.write("</ifStatement>\n")


    def compileExpression(self):
        self.compileTerm()
        while (self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() in ['+', '-', '*', '/', '&', '|', '<', '>', '=']):
            cur_symb = self.tokenizer.symbol()
            self.tokenizer.advance()
            self.compileTerm()
            if cur_symb == "*":
                self.vm.writeCall("Math.multiply", 2)
            elif cur_symb == "/":
                self.vm.writeCall("Math.divide", 2)
            else:
                self.vm.writeArithmetic(OP_COMMANDS[cur_symb])


    def compileTerm(self):
        #integer constant
        if self.tokenizer.tokenType() == INT_CONST:
            self.vm.writePush("constant", self.tokenizer.intVal())
            self.tokenizer.advance()

        #variable name
        elif self.tokenizer.tokenType() == IDENTIFIER:
            current_name = self.tokenizer.identifier()
            current_kind = self.symbol_tab.kindOf(current_name)
            current_index = self.symbol_tab.indexOf(current_name)
            conv_kind = KIND_SEGMENTS[current_kind]
            self.vm.writePush(conv_kind, current_index)
            self.tokenizer.advance()

        #paranthesized expression 
        elif self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() == "(":   
            self.tokenizer.advance()
            self.compileExpression()
            self.tokenizer.advance()

        self.out.write("<term>\n")
        t = self.tokenizer.tokenType()

        if t in (INT_CONST, STRING_CONST, KEYWORD):   
            self._write_token()

        elif t == IDENTIFIER:
            self._write_token()                      
            if self.tokenizer.tokenType() == SYMBOL:
                s = self.tokenizer.symbol()
                if s == "[":                         
                    self._write_token()
                    self.compileExpression()
                    self._write_token()              
                elif s == "(":                        
                    self._write_token()
                    self.compileExpressionList()
                    self._write_token()               
                elif s == ".":                        
                    self._write_token()               
                    self._write_token()              
                    self._write_token()              
                    self.compileExpressionList()
                    self._write_token()              

        elif t == SYMBOL:
            if self.tokenizer.symbol() == "(":        
                self._write_token()
                self.compileExpression()
                self._write_token()                  
            else:                                    
                self._write_token()
                self.compileTerm()

        self.out.write("</term>\n")

    def compileExpressionList(self):
        count = 0
        self.out.write("<expressionList>\n")
        if not (self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() == ")"):
            self.compileExpression()
            count += 1
            while self.tokenizer.tokenType() == SYMBOL and self.tokenizer.symbol() == ",":
                self._write_token()
                self.compileExpression()
                count += 1
        self.out.write("</expressionList>\n")
        return count

    def close(self):
        self.out.close()