package org.dot.m6.home;
import android.content.*;import android.database.*;import android.net.Uri;import android.os.ParcelFileDescriptor;import java.io.*;
public final class StagedApkProvider extends ContentProvider {
 private File file(Uri u)throws FileNotFoundException{if(u.getPath()==null||!u.getPath().matches("/verified-[a-f0-9-]{36}\\.apk"))throw new FileNotFoundException();File f=new File(getContext().getCacheDir(),u.getLastPathSegment());if(!f.isFile())throw new FileNotFoundException();return f;}
 public boolean onCreate(){return true;}
 public String getType(Uri u){return "application/vnd.android.package-archive";}
 public ParcelFileDescriptor openFile(Uri u,String mode)throws FileNotFoundException{if(!"r".equals(mode))throw new FileNotFoundException();return ParcelFileDescriptor.open(file(u),ParcelFileDescriptor.MODE_READ_ONLY);}
 public Cursor query(Uri u,String[] p,String s,String[] a,String sort){try{File f=file(u);String[] cols=p==null?new String[]{"_display_name","_size"}:p;MatrixCursor c=new MatrixCursor(cols);Object[] row=new Object[cols.length];for(int i=0;i<cols.length;i++){if("_display_name".equals(cols[i]))row[i]="verified.apk";else if("_size".equals(cols[i]))row[i]=f.length();}c.addRow(row);return c;}catch(FileNotFoundException e){return null;}}
 public Uri insert(Uri u,ContentValues v){throw new UnsupportedOperationException();} public int delete(Uri u,String s,String[] a){throw new UnsupportedOperationException();}public int update(Uri u,ContentValues v,String s,String[] a){throw new UnsupportedOperationException();}
}
