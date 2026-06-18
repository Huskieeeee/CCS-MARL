
import os
import subprocess
import sys

def run(cmd):
    print(">>>", " ".join(cmd))
    subprocess.check_call(cmd)

def main():
    here = os.path.dirname(__file__)
    root = os.path.abspath(os.path.join(here, ".."))
    os.chdir(root)
    run([sys.executable, os.path.join("scripts", "generate_virtual_data.py")])
    run([sys.executable, os.path.join("scripts", "plot_results.py")])

if __name__ == "__main__":
    main()
