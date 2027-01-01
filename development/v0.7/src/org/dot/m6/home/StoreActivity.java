package org.dot.m6.home;

import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.net.Uri;
import android.os.*;
import android.util.AtomicFile;
import android.widget.*;
import java.io.*;
import java.net.*;
import java.security.*;
import org.json.*;

public final class StoreActivity extends Activity {
 static final String URL=Catalog.PREFIX+"catalog.signed.json";
 static final Object CATALOG_LOCK=new Object();
 LinearLayout body; TextView status; JSONObject catalog,selected; boolean busy;
 int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 AtomicFile cache(){return new AtomicFile(new File(getFilesDir(),"catalog.json"));}
 JSONObject cached() throws Exception {
  try(InputStream in=cache().openRead()){return Catalog.verify(read(in,524288));}
 }
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  getWindow().setStatusBarColor(HomeActivity.BG);getWindow().setNavigationBarColor(HomeActivity.BG);
  ScrollView sc=new ScrollView(this);body=new LinearLayout(this);body.setOrientation(1);body.setPadding(dp(14),dp(12),dp(14),dp(12));body.setBackgroundColor(HomeActivity.BG);sc.addView(body);setContentView(sc);
  synchronized(CATALOG_LOCK){try{catalog=cached();}catch(Exception e){catalog=null;}}
  if(b!=null && catalog!=null){try{
    String saved=b.getString("selected");JSONArray entries=catalog.getJSONArray("apps");
    for(int i=0;i<entries.length();i++)if(entries.getJSONObject(i).toString().equals(saved))selected=entries.getJSONObject(i);
  }catch(Exception ignored){}}
  File[] files=getCacheDir().listFiles();if(files!=null)for(File f:files)if((f.getName().startsWith("verified-")||f.getName().startsWith("staged-"))&&System.currentTimeMillis()-f.lastModified()>7L*86400000L)f.delete();
  render();
 }
 @Override protected void onSaveInstanceState(Bundle b){if(selected!=null)b.putString("selected",selected.toString());super.onSaveInstanceState(b);}
 TextView text(String s,int n,int color){TextView v=new TextView(this);v.setText(s);v.setTextSize(n);v.setTextColor(color);return v;}
 void button(String s,Runnable r){Button b=new Button(this);b.setText(s);b.setAllCaps(false);b.setOnClickListener(v->{if(!busy)r.run();});body.addView(b,new LinearLayout.LayoutParams(-1,dp(48)));}
 void render(){
  body.removeAllViews();body.addView(text("DOT Store",26,HomeActivity.ACC));status=text("Development catalog • signed metadata",12,HomeActivity.MUT);body.addView(status);
  button("Refresh GitHub catalog",()->task(()->{try(Download h=new Download(URL);InputStream i=h.open()){accept(read(i,524288));}return "Catalog verified";}));
  button("Import signed catalog (.json)",()->pick(1));
  if(catalog==null)body.addView(text("No signed catalog loaded.",16,HomeActivity.FG));
  else {JSONArray a=catalog.optJSONArray("apps");if(a.length()==0)body.addView(text("No approved apps yet.",16,HomeActivity.FG));
   for(int n=0;n<a.length();n++){final JSONObject e=a.optJSONObject(n);button(e.optString("title")+" • verify APK",()->{selected=e;pick(2);});button("Download "+e.optString("title"),()->task(()->{Uri uri;try(Download h=new Download(e.getString("url"));InputStream in=h.open()){uri=verifyStream(in,e);}confirm(e,uri);return "APK hash and signer verified";}));}
  }
 }
 interface Work{String run()throws Exception;}
 void task(Work w){if(busy)return;busy=true;status.setText("Working…");new Thread(()->{String msg;try{msg=w.run();}catch(Exception e){msg="Rejected: "+e.getMessage();}final String result=msg;runOnUiThread(()->{busy=false;if(isFinishing()||isDestroyed())return;render();status.setText(result);});}).start();}
 static byte[] read(InputStream i,int limit)throws IOException{if(i==null)throw new IOException("No input");ByteArrayOutputStream o=new ByteArrayOutputStream();byte[] b=new byte[8192];int n;while((n=i.read(b))!=-1){if(o.size()+n>limit)throw new IOException("Size limit");o.write(b,0,n);}return o.toByteArray();}
 void accept(byte[] bytes)throws Exception{
  JSONObject v=Catalog.verify(bytes);
  synchronized(CATALOG_LOCK){
   int revision=v.getInt("revision");
   int old=getSharedPreferences("catalogFloor",0).getInt("revision",getPreferences(0).getInt("revision",0));
   JSONObject previous=null;
   try{previous=cached();}catch(FileNotFoundException e){}catch(Exception e){throw new IOException("Cached catalog invalid; clear app data to recover",e);}
   if(previous!=null){old=Math.max(old,previous.getInt("revision"));if(revision==previous.getInt("revision")&&!previous.toString().equals(v.toString()))throw new SecurityException("Conflicting catalog revision");}
   if(revision<old)throw new SecurityException("Old catalog revision");
   AtomicFile f=cache();FileOutputStream stream=f.startWrite();
   try{stream.write(bytes);f.finishWrite(stream);}catch(Exception e){f.failWrite(stream);throw e;}
   if(!getSharedPreferences("catalogFloor",0).edit().putInt("revision",revision).commit())throw new IOException("Cannot persist revision");
   catalog=v;
  }
 }
 void pick(int request){try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*").addCategory(Intent.CATEGORY_OPENABLE),request);}catch(Exception e){status.setText("File picker unavailable");}}
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);if(result!=RESULT_OK||data==null||data.getData()==null)return;Uri uri=data.getData();
  if(request==1)task(()->{try(InputStream in=getContentResolver().openInputStream(uri)){accept(read(in,524288));}return "Catalog verified";});
  else if(request==2&&selected!=null){JSONObject entry=selected;task(()->{Uri verified;try(InputStream in=getContentResolver().openInputStream(uri)){verified=verifyStream(in,entry);}confirm(entry,verified);return "APK hash and signer verified";});}
  else if(request==2)status.setText("Catalog selection expired. Choose the entry again.");
 }
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(java.util.Locale.ROOT,"%02x",x&255));return s.toString();}
 void confirm(JSONObject e,Uri uri){runOnUiThread(()->{if(!isFinishing()&&!isDestroyed())new AlertDialog.Builder(this).setTitle("Verified APK").setMessage(e.optString("title")+" (development build)").setNegativeButton("Cancel",(d,w)->discard(uri)).setOnCancelListener(d->discard(uri)).setPositiveButton("Install",(d,w)->install(uri)).show();else discard(uri);});}
 void discard(Uri uri){new File(getCacheDir(),uri.getLastPathSegment()).delete();}
 Uri verifyStream(InputStream in,JSONObject e)throws Exception{
  if(in==null)throw new IOException("No APK input");
  File stage=File.createTempFile("staged-", ".apk",getCacheDir());
  File target=new File(getCacheDir(),"verified-"+java.util.UUID.randomUUID()+".apk");
  MessageDigest h=MessageDigest.getInstance("SHA-256");long size=e.getLong("sizeBytes"),count=0;
  try{
   try(FileOutputStream o=new FileOutputStream(stage)){byte[] b=new byte[32768];int n;while((n=in.read(b))!=-1){count+=n;if(count>size)throw new SecurityException("APK size mismatch");h.update(b,0,n);o.write(b,0,n);}}
   if(count!=size||!hex(h.digest()).equals(e.getString("sha256")))throw new SecurityException("APK hash mismatch");
   PackageInfo p=getPackageManager().getPackageArchiveInfo(stage.getAbsolutePath(),PackageManager.GET_SIGNATURES);
   if(p==null||p.applicationInfo==null||!p.packageName.equals(e.getString("package"))||p.versionCode!=e.getInt("versionCode")||p.signatures==null||p.signatures.length!=1||p.applicationInfo.minSdkVersion!=e.getInt("minSdk")||p.applicationInfo.minSdkVersion>Build.VERSION.SDK_INT)throw new SecurityException("APK metadata mismatch");
   if(!hex(MessageDigest.getInstance("SHA-256").digest(p.signatures[0].toByteArray())).equals(e.getString("signerSha256")))throw new SecurityException("Signer mismatch");
   if(!stage.renameTo(target))throw new IOException("Staging failed");
   return Uri.parse("content://org.dot.m6.home.apk/"+target.getName());
  }finally{stage.delete();}
 }
 void install(Uri uri){Intent i=new Intent(Intent.ACTION_INSTALL_PACKAGE).setData(uri).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);try{startActivity(i);}catch(Exception e){discard(uri);status.setText("Android installer unavailable");}}
 static final class Download implements Closeable {
  javax.net.ssl.HttpsURLConnection c;String u;Download(String s){u=s;}
  InputStream open()throws Exception{if(!Catalog.validUrl(u))throw new SecurityException("Unapproved URL");c=(javax.net.ssl.HttpsURLConnection)new URL(u).openConnection();c.setConnectTimeout(12000);c.setReadTimeout(12000);c.setInstanceFollowRedirects(false);if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());return c.getInputStream();}
  public void close(){if(c!=null)c.disconnect();}
 }
}
