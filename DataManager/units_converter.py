import yaml
from pathlib import Path


class Units:
    """Unit conversion logic. Pure Python, no Qt dependencies."""

    def __init__(self):
        self.base_units = {}
        self.possible_units = {}
        self.physical_quantity_unit = {}
        self._load_config()

    def _load_config(self):
        config_path = Path(__file__).parent / "units_config.yaml"
        with open(config_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        self.base_units = data.get("base_units", {})
        self.possible_units = data.get("possible_units", {})
        self.physical_quantity_unit = data.get("pysical_quantity_unit", {})

    def set_base_units(self, **kwargs):
        for unit_type, unit in kwargs.items():
            if self.is_possible_unit(unit_type, unit):
                self.base_units[unit_type] = unit

    def is_possible_unit(self, unit_type, unit):
        if unit_type not in self.base_units:
            return False
        if unit not in self.possible_units.get(unit_type, {}):
            return False
        return True

    def is_base_unit(self, unit_type, unit):
        return self.is_possible_unit(unit_type, unit) and self.base_units[unit_type] == unit

    def transform_unit_to_base(self, name, unit):
        """Returns (factor, base_unit) to convert from `unit` to the base unit for `name`."""
        unit_type = self.get_unit_type(name)
        if unit_type is None or unit_type == "None":
            return 1, self.base_units.get("None", "-")
        if self.is_base_unit(unit_type, unit):
            return 1, self.base_units[unit_type]

        base = self.base_units[unit_type]
        base_mult = self.possible_units[unit_type][base]
        current_mult = self.possible_units[unit_type][unit]
        base_factor = base_mult * current_mult
        return 1 / base_factor, base

    def get_unit_type(self, name):
        """Given a column name, return its physical quantity type (e.g. 'Length', 'Force')."""
        for key, values in self.physical_quantity_unit.items():
            if name in values:
                return key
        return None
