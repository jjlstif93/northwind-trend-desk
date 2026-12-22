"""Sandbox entrypoint: copy PREDICTED.json to /output (byte-identical)."""
import os, shutil
src="/bot/PREDICTED.json" if os.path.exists("/bot/PREDICTED.json") else os.path.join(os.path.dirname(os.path.abspath(__file__)),"PREDICTED.json")
out=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
os.makedirs(out,exist_ok=True)
shutil.copyfile(src,os.path.join(out,"PREDICTED.json"))
