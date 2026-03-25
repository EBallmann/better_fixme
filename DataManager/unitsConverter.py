from enum import Enum


class Units:
    #Base units
    base_units = {"Time":"s","Length":"mm","Force":"N","Temperature":"°C","Pressure":"bar","Strain":"MPa","None":"-"}

    #Possible units
    possible_units = {"Time":{"sec":1,"s":1,"min":60,"h":3600},
                      "Length":{"um":0.001,"mm":1,"cm":10,"m":1000},
                      "Force":{"N":1,"kN":1000},
                      "Temperature":{"°C":1},
                      "Pressure":{"bar":1,"N/mm²":10,"kN/mm²":10000},
                      "Strain":{"MPa":1,"N/mm²":1,"kN/mm²":1000}}

    @classmethod
    def set_base_units(cls,**kwargs):
        for unit in kwargs:
            if cls.test_if_possible_unit(unit,kwargs[unit]):
                print(str(unit) +" set to " + str(kwargs[unit]))
                cls.base_units[unit] = (kwargs[unit])
        
    @classmethod
    def test_if_possible_unit(cls,unit_type,unit):
        if unit_type not in cls.base_units:
            print(f"{unit_type} is not defined")
        elif unit not in cls.possible_units[unit_type]:
            print(str(unit) + " is not in the list units for "+ str(unit_type))
        else:
            return True
        return False
    
    @classmethod
    def test_if_base_unit(cls,unit_type,unit):
        if cls.test_if_possible_unit(unit_type,unit) and cls.base_units[unit_type] == unit:
            return True
        else:
            return False
            
    @classmethod
    def transform_unit_to_base(cls,unit_type,unit):
        if unit_type == None:
            base_factor = 1
            base = "None"
        elif cls.test_if_base_unit(unit_type,unit):
            base = cls.base_units[unit_type]
            base_factor = 1
        else:
            base = cls.base_units[unit_type]
            base_mult = cls.possible_units[unit_type][base]
            curent_mult = cls.possible_units[unit_type][unit]
            base_factor = base_mult*curent_mult
        return base_factor, base
    
class Pysical_Quantity_to_Unit(Enum):
    Temps = "Time"
    AxialDisplacement = "Length"
    AxialGages = "Length"
    AxialExtensoRadial = "Length"
    AxialExtensoL = "Length"
    AxialExtensoE1 = "Length"
    AxialExtensoaxialCalcule = "Length"
    AxialExtensoradialCalcule = "Length"
    AxialSiaxes = "Force"
    AxialForce = "Force"
    Temperature = "Temperature"
    Pression = "Pressure"
    AxialContrainte = "Strain"
    AxialStrain = "Strain"
    dPhiphi0 = None
    dPhiphi0S = None
    ZPhiSPhiL = None
    dll0 = None
    dE1l0 = None
    R1 = None 
    R2 = None
    G1 = None
    G2 = None

    @staticmethod
    def get(value):
        try:
            # If the value exists in the enum, return it
            return Pysical_Quantity_to_Unit[value].value
        except KeyError:
            # If not, return a default string
            print(f"{value} is not a valid column name registered in Pysical_Quantity_to_Unit") 