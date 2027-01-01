"""Private, offline full-system OTA rules for this exact M6 lineage."""
import hashlib, pathlib, zipfile, subprocess, struct
BASE="e18d4e5ce5c5d9a33db282b1de9e809cdd8bb71f9eb8fef834d7f95742ab3889"
BASE_IMAGE="54d676b97f78ec9355b5d5005ad3a2e52333e8557929bd128e3feae82b47b11b"
SIZE=1048576000
MEMBERS={"META-INF/com/android/metadata","META-INF/com/google/android/update-binary","META-INF/com/google/android/updater-script","system.new.dat","system.patch.dat","system.transfer.list","META-INF/com/android/otacert"}
SCRIPT='META-INF/com/google/android/updater-script'
def require(ok,msg):
 if not ok: raise ValueError(msg)
def sha(p):
 with open(p,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def run(*a):
 return subprocess.run(a,check=True,capture_output=True,text=True).stdout
def validate_base(p):
 require(sha(p)==BASE,"Wrong v0.6 OTA digest")
 with zipfile.ZipFile(p) as z:
  require(set(z.namelist())==MEMBERS and len(z.namelist())==len(MEMBERS),"Unexpected OTA members")
  require(z.getinfo("system.new.dat").file_size==SIZE and not z.read("system.patch.dat"),"Invalid system data")
  rows=z.read("system.transfer.list").decode().splitlines()
  require(rows[:4]==["4","256000","0","0"],"Wrong transfer header")
  pos=0
  for line in rows[4:]:
   cmd,rs=line.split(); n,start,end=map(int,rs.split(","))
   require(cmd=="new" and n==2 and start==pos and end>pos,"Non-contiguous full image")
   pos=end
  require(pos*4096==SIZE,"Incomplete transfer list")
  require(z.read(SCRIPT).decode()==EXPECTED_SCRIPT,"Unexpected recovery script")
EXPECTED_SCRIPT='''getprop("ro.product.device") == "smdk7270" || abort("DOT: wrong device");
getprop("ro.product.name") == "m6" || abort("DOT: only FiiO M6 is supported");
ui_print("DOT OS M6 v0.6 TEST - system only");
show_progress(1.0, 0);
block_image_update("/dev/block/platform/13540000.dwmmc0/by-name/system", package_extract_file("system.transfer.list"), "system.new.dat", "system.patch.dat") || abort("DOT: system update failed");
set_progress(1.0);
'''
