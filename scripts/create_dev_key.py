"""Create a local test-only signing key. Never use it for Play releases."""
from pathlib import Path
import subprocess, os
root=Path(__file__).resolve().parents[1]/'.local-signing'
root.mkdir(mode=0o700,exist_ok=True)
key=root/'signing-key.pem';cert=root/'signing-cert.pem'
if key.exists() or cert.exists():
 if key.exists() and cert.exists(): print('Existing test key preserved.'); raise SystemExit(0)
 raise SystemExit('Incomplete signing directory; inspect it before continuing.')
subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-keyout',str(key),'-out',str(cert),'-days','3650','-nodes','-subj','/CN=TrailTab Development Only'],check=True)
os.chmod(key,0o600)
print('Development-only signing key created:',root)
