import numpy as np


class DataModel:
    """Pure data model for a loaded dataset. No Qt dependencies.

    Holds the dataframe, column metadata, displacement/scale transforms,
    and cut point indices. Notifies listeners via callbacks when data changes.
    """

    def __init__(self, name, df, col_list, units_list):
        self.name = name
        self.df = df
        self.col_list = col_list
        self.units_list = units_list

        n = len(col_list)
        self.delta_df = np.zeros(n)
        self.scale_df = np.ones(n)
        self.new_units_list = list(units_list)
        self.new_units_scale = np.ones(n)
        self.show_new_units = True

        self.point_before = 0
        self.point_after = len(self.df) - 1

        self.updated_col_names = {col: "" for col in self.col_list}

        # Callbacks: list of callables invoked when data changes
        self._on_change_callbacks = []

    def __repr__(self):
        return f"DataModel({self.name!r})"

    # ---- Callback system (replaces pyqtSignal for non-Qt usage) ----

    def on_change(self, callback):
        """Register a callback to be called when data changes."""
        self._on_change_callbacks.append(callback)

    def _notify_change(self):
        """Notify all registered callbacks that data has changed."""
        for cb in self._on_change_callbacks:
            cb()

    # ---- Column access ----

    def _col_index(self, col):
        """Return the index of `col` in col_list, or None if not found."""
        for n, item in enumerate(self.col_list):
            if col == item:
                return n
        return None

    def get_col_raw(self, col):
        """Return raw column data as a flat numpy array."""
        if not col:
            return None
        return self.df[[col]].to_numpy().flatten()

    def get_col_transformed(self, col):
        """Return column data with scale and displacement applied.

        If show_new_units is True, the new_units_scale is applied as well.
        """
        if not col:
            return None
        n = self._col_index(col)
        if n is None:
            return None

        unit_scale = self.new_units_scale[n] if self.show_new_units else 1
        raw = self.get_col_raw(col)
        scaled = raw * self.scale_df[n] / unit_scale
        displaced = scaled + self.delta_df[n] / unit_scale
        return displaced

    # ---- Displacement ----

    def add_displacement(self, val, col):
        """Add a displacement value to a specific column."""
        n = self._col_index(col)
        if n is None:
            return
        unit_scale = self.new_units_scale[n] if self.show_new_units else 1
        self.delta_df[n] += val * unit_scale
        self._notify_change()

    def reset_displacement(self, col_x, col_y):
        """Reset displacement to zero for the given X and Y columns."""
        for col in (col_x, col_y):
            n = self._col_index(col)
            if n is not None:
                self.delta_df[n] = 0
        self._notify_change()

    def get_displacement(self, col):
        """Return the current displacement for a column."""
        n = self._col_index(col)
        if n is not None:
            return self.delta_df[n]
        return 0.0

    # ---- Scale ----

    def set_scale(self, val, col, operation):
        """Set the scale factor for a column.

        operation: 'Multiply' or 'Divide'
        """
        n = self._col_index(col)
        if n is None:
            return
        if operation == "Multiply":
            self.scale_df[n] = val
        elif operation == "Divide":
            if val == 0:
                raise ValueError("Cannot divide by zero")
            self.scale_df[n] = 1 / val
        else:
            raise ValueError(f"Unknown scale operation: {operation}")
        self._notify_change()

    # ---- Cut points ----

    def set_before(self, idx):
        self.point_before = idx

    def set_after(self, idx):
        self.point_after = idx

    def reset_cut_points(self):
        self.point_after = len(self.df) - 1
        self.point_before = 0
        self._notify_change()

    # ---- Units ----

    def get_units(self):
        """Return the active units list (new or raw depending on show_new_units)."""
        if self.show_new_units:
            return self.new_units_list
        return self.units_list

    def set_new_units(self, new_units_list, new_units_scale):
        """Update the converted units and their scale factors."""
        self.new_units_list = new_units_list
        self.new_units_scale = new_units_scale
        self._notify_change()

    # ---- Column renaming ----

    def set_col_rename(self, old_name, new_name):
        """Set a renamed column mapping."""
        if old_name in self.updated_col_names:
            self.updated_col_names[old_name] = new_name
