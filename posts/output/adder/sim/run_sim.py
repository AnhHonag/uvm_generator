import os
import shutil
import subprocess
import sys
import argparse
import glob
import yaml
from   pathlib import Path
from   typing  import List
from   argparse import RawTextHelpFormatter

def get_argument():
    default_value = read_config()
    parser = argparse.ArgumentParser(description='Process some options.',formatter_class=RawTextHelpFormatter)
    parser.add_argument("--REPORT_COVERAGE",
                        action="store_true",
                        default=default_value["coverage"]["merge"],
                        help="Merge all coverage databases (*.ucm) and generate a single coverage report\n    + Note: To view with GUI: imc -gui -load cov_work/scope/merge \n            Or open directly with: vi cover_summary.rep")
    parser.add_argument("--SUMMARY", 
                        action="store_true",
                        default=default_value["summary"]["enable"],
                        help=("Create a summary file for the testcases\n - If --TEST_DIR is specified: generate a summary for all tests inside TEST_DIR\n    -> create file ../testcase/'{'test_dir'}'/'{'test_dir'}'_summary.log\n - If --TEST_DIR is not specified: generate a summary for all tests and save it to summary.log\n"))
    parser.add_argument('--ALL_TEST', 
                        action='store_true',
                        default=default_value["all_test"],
                        help='Run all testcases\n')
    parser.add_argument('--TEST_NAME',
                         type=str, 
                         default=default_value["test_name"],
                         help='Name of a testcase (only used for running one testcase)')
    parser.add_argument('--UVM_VERBOSITY', 
                        type=str,
                        default=default_value["uvm_verbosity"],
                        help='Set UVM_VERBOSITY (UVM_LOW, UVM_MEDIUM, UVM_HIGH, UVM_DEBUG)')
    parser.add_argument("--DUMP", 
                        action="store_true",
                        default=default_value["dump"]["enable"],
                        help="Enable waveform dumping in Xcelium (creates wave.shm database for SimVision) ")
    parser.add_argument("--COVERAGE", 
                        action="store_true", 
                        default=default_value["coverage"]["enable"],
                        help="Generate Xcelium coverage in UCM format.\nEach testcase will store results under  ./<test_name>/<scope>/***.ucm")
    parser.add_argument("--TOOL_OPTIONS",
                        type=str,
                        default=default_value["tool_options"],
                        help="Additional options to pass to xrun")
    parser.add_argument("--SEEDS",
                        type=str,
                        default=default_value["seeds"],
                        help="List of random seeds to use")
    parser.add_argument("--MAKE_RUN",
                        type=str,
                        default=default_value["make_run"],
                        help="Makefile target to run")
    parser.add_argument("--TOOL",
                        type=str,
                        default=default_value["tool"],
                        help="Simulation tool to use")

    args = parser.parse_args()

    return args

def read_config():
    with open("config.yaml", "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    return config

def main():
    global args
    args = get_argument()
    run_test(args.TEST_NAME)

def run_test(testname):
    seed_options    = f"SEED={args.SEEDS}"                  if args.SEEDS         else ""
    tool_options    = f"{args.TOOL_OPTIONS} "               if args.TOOL_OPTIONS  else ""
    dump_enable     = f"DUMP={int(args.DUMP)}"              if args.DUMP          else ""
    coverage_enable = f"COVERAGE={int(args.COVERAGE)}"      if args.COVERAGE      else ""
    verbosity       = f"VERBOSITY={args.UVM_VERBOSITY}"     if args.UVM_VERBOSITY else ""
    cmd = f"""make TOOL={args.TOOL} {args.MAKE_RUN} TEST_NAME={testname} {dump_enable} {coverage_enable} {verbosity} {seed_options} TOOL_OPTIONS="{tool_options}" """
    os.system(cmd)

    print(cmd)

if __name__ == "__main__":
    main()