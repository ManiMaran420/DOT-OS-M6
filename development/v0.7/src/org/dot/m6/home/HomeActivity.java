package org.dot.m6.home;
import android.app.*;
import android.content.*;
import android.content.pm.*;
import android.graphics.*;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioManager;
import android.os.*;
import android.provider.Settings;
import android.view.*;
import android.widget.*;
import java.util.*;

public final class HomeActivity extends Activity {
 static final int BG=0xff121615, PANEL=0xff242b28, FG=0xffedf2eb, ACC=0xffc7ef90, MUT=0xffa4afa8;
 LinearLayout root, body; TextView status; int page; ArrayList<ResolveInfo> apps=new ArrayList<>();
 int dp(int n){return Math.round(getResources().getDisplayMetrics().density*n);}
 GradientDrawable shape(int color){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(9));return d;}
 TextView t(String s,int size,int color){TextView v=new TextView(this);v.setText(s);v.setTextSize(size);v.setTextColor(color);return v;}
 Button b(String s,Runnable r){Button v=new Button(this);v.setText(s);v.setAllCaps(false);v.setTextSize(15);v.setTextColor(FG);v.setBackground(shape(PANEL));v.setOnClickListener(w->r.run());return v;}
 void button(String s,Runnable r){LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,dp(48));p.topMargin=dp(7);body.addView(b(s,r),p);}
 void open(Intent i){try{startActivity(i);}catch(ActivityNotFoundException|SecurityException e){Toast.makeText(this,"Unavailable on this firmware",Toast.LENGTH_SHORT).show();}}
 void launch(ResolveInfo a){Intent i=new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER);i.setComponent(new ComponentName(a.activityInfo.packageName,a.activityInfo.name));open(i);}
 @Override public void onCreate(Bundle state){super.onCreate(state);setVolumeControlStream(AudioManager.STREAM_MUSIC);if(state!=null)page=state.getInt("page",0);
  getWindow().setStatusBarColor(BG);getWindow().setNavigationBarColor(BG);
  root=new LinearLayout(this);root.setOrientation(1);root.setBackgroundColor(BG);root.setPadding(dp(13),dp(10),dp(13),dp(8));
  LinearLayout header=new LinearLayout(this);header.setGravity(Gravity.CENTER_VERTICAL);
  TextView brand=t("D · O · T",22,ACC);brand.setTypeface(Typeface.MONOSPACE,Typeface.BOLD);
  header.addView(brand,new LinearLayout.LayoutParams(0,-2,1));status=t("",11,MUT);header.addView(status);root.addView(header);
  ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);body=new LinearLayout(this);body.setOrientation(1);scroll.addView(body);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
  LinearLayout nav=new LinearLayout(this);String[] names={"Player","Apps","Store","Device"};
  for(int j=0;j<names.length;j++){final int k=j;LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,dp(46),1);p.setMargins(dp(2),dp(3),dp(2),0);nav.addView(b(names[j],()->{if(k==2)open(new Intent(this,StoreActivity.class));else show(k);}),p);}
  root.addView(nav);setContentView(root);
 }
 @Override public void onResume(){super.onResume();refresh();show(page);}
 @Override protected void onSaveInstanceState(Bundle s){s.putInt("page",page);super.onSaveInstanceState(s);}
 @Override public void onBackPressed(){if(page!=0)show(0);}
 ActivityManager.MemoryInfo mem(){ActivityManager.MemoryInfo m=new ActivityManager.MemoryInfo();((ActivityManager)getSystemService(ACTIVITY_SERVICE)).getMemoryInfo(m);return m;}
 int battery(){Intent s=registerReceiver(null,new IntentFilter(Intent.ACTION_BATTERY_CHANGED));if(s==null)return -1;int level=s.getIntExtra("level",-1),scale=s.getIntExtra("scale",100);return level<0||scale<=0?-1:100*level/scale;}
 void refresh(){int bat=battery();status.setText((bat<0?"—":bat+"%")+" · "+mem().availMem/1048576+" MB");
  Set<String> seen=new HashSet<>();apps.clear();
  for(ResolveInfo a:getPackageManager().queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER),0)){
   String p=a.activityInfo.packageName;if(!p.equals(getPackageName())&&seen.add(p))apps.add(a);}
  apps.sort((a,b)->String.CASE_INSENSITIVE_ORDER.compare(a.loadLabel(getPackageManager()).toString(),b.loadLabel(getPackageManager()).toString()));
 }
 void show(int p){page=p;body.removeAllViews(); if(p==1){body.addView(t("Applications",24,FG));for(ResolveInfo a:apps)button(a.loadLabel(getPackageManager()).toString(),()->launch(a));}
 else if(p==3){body.addView(t("Device",24,FG));ActivityManager.MemoryInfo m=mem();body.addView(t("Android "+Build.VERSION.RELEASE+"\n"+m.availMem/1048576+" / "+m.totalMem/1048576+" MB available\nBattery "+(battery()<0?"Unknown":battery()+"%"),15,MUT));button("Wi-Fi",()->open(new Intent(Settings.ACTION_WIFI_SETTINGS)));button("Bluetooth",()->open(new Intent(Settings.ACTION_BLUETOOTH_SETTINGS)));button("Display & sleep",()->open(new Intent(Settings.ACTION_DISPLAY_SETTINGS)));button("Storage",()->open(new Intent(Settings.ACTION_INTERNAL_STORAGE_SETTINGS)));button("Android settings",()->open(new Intent(Settings.ACTION_SETTINGS)));}
 else {body.addView(new Wave(this),new LinearLayout.LayoutParams(-1,dp(112)));body.addView(t("Music",28,FG));body.addView(t("Launch your music player",13,MUT));boolean found=false;
  for(ResolveInfo a:apps){String l=a.loadLabel(getPackageManager()).toString().toLowerCase(Locale.ROOT);if("com.fiio.music".equals(a.activityInfo.packageName)||l.contains("fiio")&&l.contains("music")){button("Open FiiO Music",()->launch(a));found=true;break;}}
  if(!found)button("Choose music application",()->show(1));
  button("Open audio file",()->{try{startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).setType("audio/*").addCategory(Intent.CATEGORY_OPENABLE),42);}catch(Exception e){Toast.makeText(this,"File picker unavailable",Toast.LENGTH_SHORT).show();}});
  body.addView(t("Media volume",14,ACC));AudioManager audio=(AudioManager)getSystemService(AUDIO_SERVICE);SeekBar seek=new SeekBar(this);seek.setMax(audio.getStreamMaxVolume(AudioManager.STREAM_MUSIC));seek.setProgress(audio.getStreamVolume(AudioManager.STREAM_MUSIC));seek.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onProgressChanged(SeekBar s,int n,boolean user){if(user)try{audio.setStreamVolume(AudioManager.STREAM_MUSIC,n,0);}catch(SecurityException ex){Toast.makeText(HomeActivity.this,"Volume control unavailable",Toast.LENGTH_SHORT).show();}}public void onStartTrackingTouch(SeekBar s){}public void onStopTrackingTouch(SeekBar s){}});body.addView(seek);
 }}
 @Override protected void onActivityResult(int request,int result,Intent data){super.onActivityResult(request,result,data);if(request==42&&result==RESULT_OK&&data!=null&&data.getData()!=null)open(new Intent(Intent.ACTION_VIEW).setDataAndType(data.getData(),"audio/*").addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION));}
 static class Wave extends View{Paint p=new Paint(3);Wave(Context c){super(c);}protected void onDraw(Canvas c){super.onDraw(c);float dx=getWidth()/29f,dy=getHeight()/9f;for(int x=0;x<28;x++)for(int y=0;y<8;y++){p.setColor(Math.abs(y-3.5)<1+2.7*Math.abs(Math.sin(x*.38))?ACC:0xff2e3b30);c.drawCircle(dx*(x+1),dy*(y+1),Math.min(dx,dy)*.16f,p);}}}
}
