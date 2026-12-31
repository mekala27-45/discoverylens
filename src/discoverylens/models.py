from dataclasses import dataclass,field
@dataclass
class Interview:
    participant:str; segment:str; date:str; turns:list; company_size:str="unknown"; role:str="unknown"
@dataclass
class Quote:
    participant:str; segment:str; theme:str; text:str; intensity:float; sentiment:str
@dataclass
class ThemeResult:
    name:str; mentions:int; participants:list; segments:dict; intensity:float
    opportunity:float; quotes:list=field(default_factory=list); workarounds:int=0
    pay_signals:int=0; positive:int=0; negative:int=0
