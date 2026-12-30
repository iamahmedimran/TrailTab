"""Compile android/src into android/classes.dex. Only needed after editing the Java files; normal builds use the committed classes.dex.

Needs a JDK plus android.jar and either d8 or dx. Set ANDROID_JAR and DX (path to d8, dx or dalvik-exchange) if they are not found.
On Debian or Ubuntu: apt install libandroid-23-java dalvik-exchange
"""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root));import build
from release_config import MIN_SDK
jar=os.environ.get('ANDROID_JAR','/usr/share/java/com.android.android-23.jar');dx=os.environ.get('DX') or shutil.which('d8') or shutil.which('dx') or shutil.which('dalvik-exchange')
if not Path(jar).is_file() or not dx:raise SystemExit(__doc__)
with tempfile.TemporaryDirectory() as t:
 subprocess.run(['javac','--release','8','-Xlint:-options','-cp',jar,'-d',t+'/c',*map(str,build.java_sources()),*map(str,(root/'android/stubs').rglob('*.java'))],check=True)
 shutil.rmtree(t+'/c/android') # stubs only help the compiler; the phone has the real classes
 classes=sorted(map(str,Path(t,'c').rglob('*.class')))
 if Path(dx).name.startswith('d8'):subprocess.run([dx,'--release','--min-api',str(MIN_SDK),'--lib',jar,'--output',t,*classes],check=True)
 else:subprocess.run([dx,'--dex','--min-sdk-version='+str(MIN_SDK),'--output='+t+'/classes.dex',t+'/c'],check=True)
 shutil.copyfile(t+'/classes.dex',root/'android/classes.dex')
(root/'android/classes.dex.src.sha256').write_text(build.source_hash()+'\n')
print('Built android/classes.dex')
