import yaml, pprint

class Units:
    base_units = {}
    possible_units = {}

    def __init__(self):
        if not self.base_units:
            self.get_units_config()
            
    @classmethod
    def get_units_config(cls):
        with open("DataManager/units_config.yaml", "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # --- Extract YAML data ---
        cls.base_units = data.get("base_units", {})
        cls.possible_units = data.get("possible_units", {})
        cls.pysical_quantity_unit = data.get("pysical_quantity_unit",{})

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
    def transform_unit_to_base(cls,name,unit):
        unit_type = cls.get_unit_type(name)
        if unit_type == "None" or unit_type == None:
            base_factor = 1
            base = cls.base_units["None"]
        elif cls.test_if_base_unit(unit_type,unit):
            base = cls.base_units[unit_type]
            base_factor = 1
        else:
            base = cls.base_units[unit_type]
            base_mult = cls.possible_units[unit_type][base]
            curent_mult = cls.possible_units[unit_type][unit]
            base_factor = base_mult*curent_mult
        return 1/base_factor, base
    
    @classmethod
    def get_unit_type(cls,name):
        for key, values in cls.pysical_quantity_unit.items():
            if name in values:
                return key
        return None
