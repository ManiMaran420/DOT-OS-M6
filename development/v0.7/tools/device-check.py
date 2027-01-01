#!/usr/bin/env python3
"""Read-only M6 evidence. Output may contain private device/network information."""
import argparse,subprocess,json,pathlib,datetime,shutil,re
p=argparse.ArgumentParser();p.add_argument('--serial');p.add_argument('--phase',choices=['stock','apk','candidate','rollback'],default='stock');p.add_argument('--out',required=True,type=pathlib.Path);a=p.parse_args()
if a.out.exists():p.error("Report already exists")
if not shutil.which("adb"):p.error("adb is not installed")
adb=['adb']+(['-s',a.serial] if a.serial else [])
def shell(*args):
 try:
  r=subprocess.run(adb+['shell',*args],capture_output=True,text=True,timeout=45)
  return {'exit':r.returncode,'output':r.stdout,'errors':r.stderr}
 except subprocess.TimeoutExpired:return {'exit':124,'output':'','errors':'timeout'}
def prop(k):
 r=shell('getprop',k)
 if r['exit']!=0:raise SystemExit("ADB unavailable or unauthorized")
 return r['output'].strip()
if (prop('ro.product.device'),prop('ro.product.name'))!=('smdk7270','m6'):raise SystemExit("Wrong device")
checks={
 'build':('getprop','ro.build.fingerprint'),'abis':('getprop','ro.product.cpu.abilist'),'kernel':('uname','-a'),'boot':('getprop','sys.boot_completed'),'cmdline':('cat','/proc/cmdline'),'mounts':('cat','/proc/mounts'),'partitions':('cat','/proc/partitions'),
 'system_partition':('ls','-l','/dev/block/platform/13540000.dwmmc0/by-name/system'),'modules':('cat','/proc/modules'),'mem':('cat','/proc/meminfo'),'pss':('dumpsys','meminfo','org.dot.m6.home'),'battery':('dumpsys','battery'),'power':('dumpsys','power'),'audio':('dumpsys','media.audio_flinger'),'policy':('dumpsys','media.audio_policy'),'session':('dumpsys','media_session'),'alsa':('cat','/proc/asound/cards'),'pcm':('cat','/proc/asound/pcm'),'storage':('df','/system','/data'),'selinux':('getenforce',),'home':('dumpsys','package','org.dot.m6.home'),'stock_launcher':('dumpsys','package','com.android.launcher3'),'music':('dumpsys','package','com.fiio.music'),'ime':('settings','get','secure','default_input_method'),'keys':('cat','/proc/bus/input/devices'),'display':('wm','size'),'wifi':('dumpsys','wifi'),'bluetooth':('dumpsys','bluetooth_manager'),'usb':('dumpsys','usb'),'services':('service','list'),'errors':('logcat','-d','-t','300','*:E')}
results={k:shell(*v) for k,v in checks.items()}
# The by-name link is resolved read-only. Linux exports capacity in 512-byte sectors.
part=shell('readlink','-f','/dev/block/platform/13540000.dwmmc0/by-name/system')
results['system_partition_resolved']=part
node=part['output'].strip().split('/')[-1]
capacity=None
if part['exit']==0 and re.fullmatch(r'mmcblk[0-9]+p[0-9]+',node):
 size=shell('cat','/sys/class/block/'+node+'/size')
 results['system_sector_count']=size
 if size['exit']==0 and size['output'].strip().isdigit():capacity=int(size['output'].strip())*512
r={'date':datetime.datetime.now(datetime.timezone.utc).isoformat(),'phase':a.phase,
   'system_capacity_bytes':capacity,'system_capacity_gate':('pass' if capacity>=1048576000 else 'fail') if capacity is not None else 'unknown',
   'boot_completed':results['boot']['exit']==0 and results['boot']['output'].strip()=='1',
   'checks':results,'manual_gates':{'backup':'unverified','official_restore':'unverified','recovery_acceptance':'unverified','audio_tests':'unverified'}}
with a.out.open('x') as out:json.dump(r,out,indent=2)
print("Private report saved. Review network addresses, identifiers and logs before sharing. No settings or partitions changed.")
