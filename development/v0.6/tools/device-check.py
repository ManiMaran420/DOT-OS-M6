#!/usr/bin/env python3
"""Read-only device report. Run before/after playback and screen-off test."""
import argparse,subprocess,json,pathlib
p=argparse.ArgumentParser();p.add_argument('--serial');p.add_argument('--out',required=True);a=p.parse_args()
adb=['adb']+(['-s',a.serial] if a.serial else [])
def shell(*args):
 r=subprocess.run(adb+['shell',*args],capture_output=True,text=True,timeout=30);return {'exit':r.returncode,'output':r.stdout,'errors':r.stderr}
assert shell('getprop','ro.product.device')['output'].strip()=='smdk7270','Connect authorized M6 only'
assert shell('getprop','ro.product.name')['output'].strip()=='m6'
checks={'build':('getprop','ro.build.fingerprint'),'kernel':('uname','-r'),'mem':('cat','/proc/meminfo'),'battery':('dumpsys','battery'),'power':('dumpsys','power'),'audio':('dumpsys','media.audio_flinger'),'policy':('dumpsys','media.audio_policy'),'alsa':('cat','/proc/asound/cards'),'pcm':('cat','/proc/asound/pcm'),'storage':('df','/system','/data'),'selinux':('getenforce',),'home':('dumpsys','package','org.dot.m6.home'),'ime':('settings','get','secure','default_input_method'),'keys':('cat','/proc/bus/input/devices')}
r={k:shell(*v) for k,v in checks.items()}
pathlib.Path(a.out).write_text(json.dumps(r,indent=2));print('Review private report before sharing. No settings or partitions changed.')
