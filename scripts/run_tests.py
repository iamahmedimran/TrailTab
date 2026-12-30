"""Run the app's automated regression tests; optional real-browser smoke test."""
from pathlib import Path
import subprocess, os, sys, argparse
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--browser',action='store_true')
args=parser.parse_args()
env=dict(os.environ,TZ='Asia/Dhaka')
tests=sorted((root/'tests').glob('test_*.js'))
for p in tests:
 print('RUN',p.name,flush=True)
 subprocess.run(['node',str(p)],cwd=root,env=env,check=True)
if args.browser:
 browser=sorted((root/'tests').glob('test_*browser.py'))
 for p in browser:
  print('RUN',p.name,flush=True)
  subprocess.run([sys.executable,str(p)],cwd=root,env=env,check=True)
 tests+=browser
print(f'PASS: {len(tests)} automated suites.')
