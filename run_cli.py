#!/usr/bin/env python3
"""Command-line interface for better_fixme.

Uses the pure logic layer (DataManager) directly — no Qt required.

Usage:
    python run_cli.py <path_to_folder_or_raw_file> [--load-config] [--save-config]
    python run_cli.py <path> --info
    python run_cli.py <path> --set-cut-before 100 --set-cut-after 5000 --save-config
    python run_cli.py <path> --displace "Axial Displacement" 0.5 --save-config
"""

import sys
import argparse

from DataManager import DataModel, RawFileLoader, ConfigSaver, Units


def main():
    parser = argparse.ArgumentParser(description="better_fixme CLI — data editing without GUI")
    parser.add_argument("path", help="Path to a folder containing a .raw file, or a .raw file directly")
    parser.add_argument("--info", action="store_true", help="Print dataset info (columns, units, row count)")
    parser.add_argument("--load-config", action="store_true", help="Load existing fixme_info.yaml config")
    parser.add_argument("--save-config", action="store_true", help="Save current state to fixme_info.yaml")
    parser.add_argument("--set-cut-before", type=int, default=None, help="Set the 'before' cut point index")
    parser.add_argument("--set-cut-after", type=int, default=None, help="Set the 'after' cut point index")
    parser.add_argument("--displace", nargs=2, metavar=("COLUMN", "VALUE"),
                        action="append", default=[],
                        help="Add displacement to a column (can be used multiple times)")
    parser.add_argument("--scale", nargs=3, metavar=("COLUMN", "VALUE", "OPERATION"),
                        action="append", default=[],
                        help="Set scale for a column: COLUMN VALUE Multiply|Divide")
    parser.add_argument("--print-col", metavar="COLUMN",
                        help="Print transformed values for a column (first 20 rows)")
    args = parser.parse_args()

    # ---- Load data ----
    try:
        loader = RawFileLoader(args.path)
        name, df, columns, units, name_mismatch = loader.load()
    except (FileNotFoundError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if name_mismatch:
        print(f"Warning: file name '{loader.raw_file.stem}' differs from test name '{name}'",
              file=sys.stderr)

    data_model = DataModel(name, df, columns, units)
    config_saver = ConfigSaver.from_raw_file(loader.raw_file)

    # ---- Load config if requested ----
    if args.load_config:
        success, reason = config_saver.load(data_model)
        if success:
            print(f"Loaded config from {config_saver.path}")
        else:
            print(f"Could not load config: {reason}", file=sys.stderr)
            sys.exit(1)

    # ---- Info ----
    if args.info:
        print(f"Test name: {data_model.name}")
        print(f"Rows: {len(data_model.df)}")
        print(f"Cut range: [{data_model.point_before}, {data_model.point_after}]")
        print(f"\nColumns ({len(data_model.col_list)}):")
        units_converter = Units()
        for col_name, unit in zip(data_model.col_list, data_model.units_list):
            unit_type = units_converter.get_unit_type(col_name) or "—"
            disp = data_model.get_displacement(col_name)
            disp_str = f"  displacement={disp}" if disp != 0 else ""
            print(f"  {col_name:30s}  [{unit:6s}]  type={unit_type}{disp_str}")
        return

    # ---- Apply modifications ----
    if args.set_cut_before is not None:
        data_model.set_before(args.set_cut_before)
        print(f"Set cut before: {args.set_cut_before}")

    if args.set_cut_after is not None:
        data_model.set_after(args.set_cut_after)
        print(f"Set cut after: {args.set_cut_after}")

    for col_name, value_str in args.displace:
        value = float(value_str)
        data_model.add_displacement(value, col_name)
        print(f"Added displacement {value} to '{col_name}'")

    for col_name, value_str, operation in args.scale:
        value = float(value_str)
        try:
            data_model.set_scale(value, col_name, operation)
            print(f"Set scale {operation} {value} on '{col_name}'")
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

    # ---- Print column ----
    if args.print_col:
        transformed = data_model.get_col_transformed(args.print_col)
        if transformed is None:
            print(f"Error: column '{args.print_col}' not found", file=sys.stderr)
            sys.exit(1)
        print(f"\n'{args.print_col}' (first 20 rows, transformed):")
        for i, val in enumerate(transformed[:20]):
            print(f"  [{i:5d}] {val:.6f}")
        if len(transformed) > 20:
            print(f"  ... ({len(transformed)} total rows)")

    # ---- Save config if requested ----
    if args.save_config:
        config_saver.save(data_model)
        print(f"Saved config to {config_saver.path}")


if __name__ == "__main__":
    main()
