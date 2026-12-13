class SymbolTable:

    def __init__(self):
        self.class_level_dict = dict()
        self.subroutine_level_dict = dict()
        self.static_index = 0
        self.field_index = 0
        self.arg_index = 0
        self.var_index = 0



    def reset(self):
        self.subroutine_level_dict.clear()
        self.arg_index = 0
        self.var_index = 0
    

    def define(self, name, type, kind):
        if kind in ["STATIC", "FIELD"]:
            if kind == "STATIC":
                self.class_level_dict[name] = (type, kind, self.static_index)
                self.static_index += 1
            
            elif kind == "FIELD":
                self.class_level_dict[name] = (type, kind, self.field_index)
                self.field_index += 1

        elif kind in ["VAR", "ARG"]:
            if kind == "VAR":
                self.subroutine_level_dict[name] = (type, kind, self.var_index)
                self.var_index += 1

            elif kind == "ARG":
                self.subroutine_level_dict[name] = (type, kind, self.arg_index)
                self.arg_index += 1

    def varCount(self, kind):
        if kind == "STATIC":
            return int(self.static_index)
        elif kind == "FIELD":
            return int(self.field_index)
        elif kind == "VAR":
            return int(self.var_index)
        elif kind == "ARG":
            return int(self.arg_index)

    def kindOf(self, name):
        if name in self.subroutine_level_dict:
            return self.subroutine_level_dict[name][1]
        elif name in self.class_level_dict:
            return self.class_level_dict[name][1]
        else: 
            return None
        
    
    def typeOf(self, name):
        if name in self.subroutine_level_dict:
            return self.subroutine_level_dict[name][0]
        elif name in self.class_level_dict:
            return self.class_level_dict[name][0]
        else: 
            return None

  
    def indexOf(self, name):
        if name in self.subroutine_level_dict:
            return self.subroutine_level_dict[name][2]
        elif name in self.class_level_dict:
            return self.class_level_dict[name][2]
        else: 
            return None


