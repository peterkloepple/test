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
    return subprocess.Popen([SDK+"/emulator/emulator","-avd","PA_Galaxy","-port","5584","-no-window","-gpu","swiftshader_indirect","-no-audio","-no-boot-anim","-no-snapshot","-writable-system","-timezone","Europe/Berlin"],env=env,stdout=open("/tmp/emu.txt","a"),stderr=subprocess.STDOUT)
def ident(): print("IDENT",[A("shell","getprop",k) for k in ("ro.product.manufacturer","ro.product.brand","ro.product.model","ro.product.device","ro.build.fingerprint")])
p=start()
if not boot(): print(open("/tmp/emu.txt").read()[-4000:]); sys.exit(1)
ident()
def bid(): return A("shell","cat /proc/sys/kernel/random/boot_id",t=15)
def rb():
    o=bid(); A("reboot"); t0=time.time()
    while time.time()-t0<300:
        b=bid()
        if len(b)==36 and b!=o and A("shell","getprop sys.boot_completed",t=15)=="1": print("REBOOT %ds"%(time.time()-t0)); return
        time.sleep(2)
    print("REBOOT FAIL")
def root():
    A("root")
    for _ in range(20):
        time.sleep(1)
        if A("shell","id -u",t=10)=="0": print("root ok"); return
    print("root FAIL")
root(); A("remount",t=180); rb(); root(); print(A("remount",t=180)[-40:])
A("shell","for f in /system/build.prop /product/etc/build.prop /system_ext/etc/build.prop /vendor/build.prop /vendor/odm/etc/build.prop /odm/etc/build.prop; do [ -f $f ] && sed -i -e 's/^\\(ro\\.product\\..*manufacturer\\)=.*/\\1=samsung/' -e 's/^\\(ro\\.product\\..*brand\\)=.*/\\1=samsung/' -e 's/^\\(ro\\.product\\..*model\\)=.*/\\1=SM-S918B/' $f; done; setprop persist.sys.locale de-DE; settings put global device_name 'Galaxy S23 Ultra'; sync")
rb(); ident(); print("LOC",A("shell","getprop persist.sys.locale"),A("shell","settings get global device_name"),A("shell","date"))
print("ROT",A("emu","rotate")); A("emu","rotate")
urllib.request.urlretrieve("https://github.com/peterkloepple/test/releases/download/android-latest/PA_DJ_Planer.apk","/tmp/a.apk")
print("INSTALL",A("install","-r","-g","/tmp/a.apk",t=300)); print("APPS",A("shell","pm list packages -3"))
print("DUMP",A("shell","dumpsys package de.tpfeiffer.padjplaner | grep -E 'versionName|lastUpdateTime'"))
print("LAUNCH","Events injected: 1" in A("shell","monkey -p de.tpfeiffer.padjplaner -c android.intent.category.LAUNCHER 1")); time.sleep(20)
print("LOG",A("shell","logcat -d -v time -t 4000 AndroidRuntime:E python.stdout:I python.stderr:W *:S")[-600:])
A("shell","am start -a android.settings.DEVICE_INFO_SETTINGS"); time.sleep(8)
import base64
d=subprocess.run([adb,"-s","emulator-5584","exec-out","screencap","-p"],capture_output=True,env=env).stdout
open("/tmp/s.png","wb").write(d); subprocess.call(["convert","/tmp/s.png","-resize","320x","/tmp/s.jpg"])
print("PIC_S"); print(base64.encodebytes(open("/tmp/s.jpg" if os.path.exists("/tmp/s.jpg") else "/tmp/s.png","rb").read()).decode()); print("PIC_E")
A("emu","kill"); print("EXIT",p.wait(40))
