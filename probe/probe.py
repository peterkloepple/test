# Emulator probe: direct download from Google, hand written AVD, Samsung identity
import os,re,sys,time,zipfile,hashlib,subprocess,urllib.request
import xml.etree.ElementTree as ET
B="https://dl.google.com/android/repository/"
R=os.path.expanduser("~/pasim"); SDK=R+"/sdk"; HOME=R+"/avdhome"; AVD=HOME+"/avd"
os.makedirs(SDK,exist_ok=True); os.makedirs(AVD+"/PA_Galaxy.avd",exist_ok=True)
def get(u):
    with urllib.request.urlopen(u,timeout=60) as r: return r.read()
def index(base,stem):
    for n in range(6,0,-1):
        try: d=get(base+"%s2-%d.xml"%(stem,n)); print("INDEX",stem,n,len(d)); return ET.fromstring(d)
        except Exception as e: print("no",stem,n,e)
def packs(root,osn):
    out={}
    for p in root.iter("remotePackage"):
        ch=p.find("channelRef")
        if ch is not None and ch.get("ref")!="channel-0": continue
        for a in p.iter("archive"):
            h=a.findtext("host-os"); ar=a.findtext("host-arch")
            if h not in (None,osn) or ar not in (None,"x64"): continue
            c=a.find("complete"); rv=p.find("revision")
            v=tuple(int(rv.findtext(k) or 0) for k in ("major","minor","micro"))
            o=(v,c.findtext("url"),int(c.findtext("size")),c.find("checksum").text,c.find("checksum").get("type"),p.find("uses-license").get("ref"))
            if p.get("path") not in out or v>out[p.get("path")][0]: out[p.get("path")]=o
    return out
r=index(B,"repository"); s=index(B+"sys-img/google_apis/","sys-img")
for l in r.iter("license"): print("LIC",l.get("id"),len(l.text))
w=packs(r,"windows"); print("WIN",w["emulator"],w["platform-tools"])
si=packs(s,"windows")
for k,v in si.items():
    if k.endswith("x86_64"): print("IMG",k,v[:3],v[4:])
IM="system-images;android-34;google_apis;x86_64"
l=packs(r,"linux")
def inst(base,o,to):
    d=get(base+o[1]); assert hashlib.new(o[4].replace("-",""),d).hexdigest()==o[3],"hash"
    open("/tmp/x.zip","wb").write(d); os.makedirs(to,exist_ok=True)
    subprocess.check_call(["unzip","-q","-o","/tmp/x.zip","-d",to]); print("OK",o[1],os.listdir(to))
inst(B,l["emulator"],SDK); inst(B,l["platform-tools"],SDK)
inst(B+"sys-img/google_apis/",packs(s,"linux")[IM],SDK+"/system-images/android-34/google_apis")
os.makedirs(SDK+"/platforms",exist_ok=True)
open(AVD+"/PA_Galaxy.ini","w").write("avd.ini.encoding=UTF-8\npath=%s/PA_Galaxy.avd\npath.rel=avd/PA_Galaxy.avd\ntarget=android-34\n"%AVD)
open(AVD+"/PA_Galaxy.avd/config.ini","w").write("""AvdId=PA_Galaxy
avd.ini.encoding=UTF-8
avd.ini.displayname=PA Galaxy
PlayStore.enabled=false
abi.type=x86_64
hw.cpu.arch=x86_64
hw.cpu.ncore=2
hw.ramSize=3072
vm.heapSize=256
disk.dataPartition.size=6G
hw.lcd.width=1080
hw.lcd.height=2316
hw.lcd.density=420
hw.keyboard=yes
hw.mainKeys=no
hw.gpu.enabled=yes
hw.gpu.mode=auto
hw.audioInput=no
hw.sdCard=no
showDeviceFrame=no
skin.name=1080x2316
skin.path=1080x2316
tag.id=google_apis
image.sysdir.1=system-images/android-34/google_apis/x86_64/
""")
env=dict(os.environ,ANDROID_SDK_ROOT=SDK,ANDROID_HOME=SDK,ANDROID_AVD_HOME=AVD,ANDROID_EMULATOR_HOME=HOME)
adb=SDK+"/platform-tools/adb"
def A(*a,t=60):
    try:
        p=subprocess.run([adb,"-s","emulator-5584",*a],capture_output=True,text=True,timeout=t,env=env); return (p.stdout+p.stderr).strip()
    except subprocess.TimeoutExpired: return "TIMEOUT"
def boot(t=300):
    t0=time.time()
    while time.time()-t0<t:
        if A("shell","getprop","sys.boot_completed",t=15)=="1": print("BOOT %ds"%(time.time()-t0)); return True
        time.sleep(3)
    print("NOBOOT"); return False
print(subprocess.run([SDK+"/emulator/emulator","-accel-check"],capture_output=True,text=True,env=env))
def start():
    return subprocess.Popen([SDK+"/emulator/emulator","-avd","PA_Galaxy","-port","5584","-gpu","swiftshader_indirect","-no-audio","-no-boot-anim","-no-snapshot","-writable-system","-timezone","Europe/Berlin"],env=env,stdout=open("/tmp/emu.txt","a"),stderr=subprocess.STDOUT)
def ident(): print("IDENT",[A("shell","getprop",k) for k in ("ro.product.manufacturer","ro.product.brand","ro.product.model","ro.product.device","ro.build.fingerprint")])
p=start()
if not boot(): print(open("/tmp/emu.txt").read()[-4000:]); sys.exit(1)
ident()

import re
def host(t): 
    p=subprocess.Popen(["xclip","-selection","clipboard"],stdin=subprocess.PIPE); p.stdin.write(t.encode()); p.stdin.close()
def hget():
    try: return subprocess.run(["xclip","-selection","clipboard","-o"],capture_output=True,timeout=8).stdout.decode()
    except Exception as e: return repr(e)
def ui():
    A("shell","uiautomator dump /sdcard/u.xml"); return A("shell","cat /sdcard/u.xml")
def fld():
    m=re.search(r'<node[^>]*class="android.widget.EditText"[^>]*>',ui()); return re.search(r' text="([^"]*)"',m[0])[1] if m else "NO FIELD"
time.sleep(25)
os.system("strings -n 6 %s/emulator/qemu/linux-x86_64/qemu-system-x86_64 | grep -i 'clipboard' | head -40"%SDK)
A("shell","settings put secure show_ime_with_hard_keyboard 0")
A("shell","am start -a android.intent.action.INSERT -t vnd.android.cursor.dir/contact"); time.sleep(12)
u=ui(); print("UI",len(u),re.findall(r'class="android.widget.EditText"[^>]*bounds="([^"]*)"',u)[:3], re.findall(r'text="([^"]+)"',u)[:12])
def tapfield():
    b=re.search(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',ui())
    if b: x=list(map(int,b.groups())); A("shell","input tap %d %d"%((x[0]+x[2])//2,(x[1]+x[3])//2)); time.sleep(1)
    return bool(b)
if not tapfield():
    A("shell","am start -a android.settings.APP_SEARCH_SETTINGS"); time.sleep(8); print("FALLBACK",tapfield())
for t in ("Hallo PC 123","Grüße äöüß €"):
    host(t); time.sleep(3); A("shell","input keycombination 113 29"); A("shell","input keyevent 67"); A("shell","input keyevent 279"); time.sleep(2); print("PC->HANDY",repr(t),"=>",repr(fld()))
A("shell","input keycombination 113 29"); A("shell","input keyevent 67"); A("shell","input text VomHandy77"); time.sleep(1); A("shell","input keycombination 113 29"); A("shell","input keycombination 113 31"); time.sleep(3); print("HANDY->PC",repr(hget()))
os.makedirs("/tmp/f",exist_ok=True); fs=["/tmp/f/Line-up Größe & Übersicht (1).pdf","/tmp/f/b'ild.txt"]
for f in fs: open(f,"wb").write(os.urandom(200000))
print("PUSH",A("push",*fs,"/sdcard/Download/"))
print("SCAN",A("shell","content call --method scan_volume --uri content://media --arg external_primary")); time.sleep(2)
print("MEDIA",A("shell","content query --uri content://media/external/file --projection _display_name:_size --where \"relative_path='Download/'\""))
print("LIST",A("shell","find /sdcard/Download /sdcard/Documents /sdcard/Pictures /sdcard/DCIM /sdcard/Movies /sdcard/Music -type f -not -path '*/.*' -exec stat -c '%s|%Y|%n' {} + 2>/dev/null"))
os.makedirs("/tmp/g",exist_ok=True); print("PULL",A("pull","-a","/sdcard/Download/"+os.path.basename(fs[0]),"/tmp/g/")); print("SAME",open("/tmp/g/"+os.path.basename(fs[0]),"rb").read()==open(fs[0],"rb").read())
print("RM",A("shell","rm -- '/sdcard/Download/b'\\''ild.txt'"),A("shell","ls /sdcard/Download"))
A("emu","kill")
