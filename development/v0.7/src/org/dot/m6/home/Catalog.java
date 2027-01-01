package org.dot.m6.home;
import android.util.Base64;
import org.json.*;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.nio.charset.StandardCharsets;
final class Catalog {
 static final String PUB="MIIBojANBgkqhkiG9w0BAQEFAAOCAY8AMIIBigKCAYEA0dn8WEeH7SjpMiRuRW+1x9wTCbGgw/4bujTuaPmGSDC/vqpsZkRCXsuXDQqA365AeuXymiRY88i3XCo2hpdFW0XlDs7fkFFufNS71dD+gMf1oP1z1ZnsVoRuPpi0hwA3ltBe+6JVGqaBkU0h4eHBHjUnI1rnSy3lX0lYXiKV/1R3/QP1V2U5eAvtGFOFz29sUSiNjoGnP3yvud2NyhtQi7jRG9lhJdlyubUAqUDHristj5ZRcnqATkCRllWyjTwz0wxeYNCeJH+GfB61Jkpq66vt1urUjnaoe03Cw2iW1sqf/UwAkJk0O5wZ0UVFXM2SUiEs0XHzICL8TPjOgGkDvE5lYsMtsezmAUilMDRxamWfMjh6yesPuQNuw8iE2IoVyq1mjDm6vgj3cMiLevbnqzScIG7DwIfkiDfEX49ijLmuuUT0+INgIA14uuqMHSTF7+7a867HuVDRKU/T02rmQ0P3AeOfRek2DSQraa2K4Yf5v+fFcwM9ElYoMgc45SdJAgMBAAE=";
 static final String PREFIX="https://raw.githubusercontent.com/ManiMaran420/DOT-OS-M6/main/appstore/";
 static boolean validUrl(String u){return u.startsWith(PREFIX)&&u.substring(PREFIX.length()).matches("[A-Za-z0-9_/-]+[A-Za-z0-9_.-]+")&&!u.contains("..");}
 static JSONObject verify(byte[] envelope)throws Exception{
  JSONObject e=new JSONObject(new String(envelope,StandardCharsets.UTF_8));
  byte[] payload=Base64.decode(e.getString("payload"),Base64.DEFAULT),sig=Base64.decode(e.getString("signature"),Base64.DEFAULT);
  if(payload.length>262144)throw new SecurityException("Catalog too large");
  Signature s=Signature.getInstance("SHA256withRSA");s.initVerify(KeyFactory.getInstance("RSA").generatePublic(new X509EncodedKeySpec(Base64.decode(PUB,Base64.DEFAULT))));s.update(payload);
  if(!s.verify(sig))throw new SecurityException("Catalog signature mismatch");
  JSONObject c=new JSONObject(new String(payload,StandardCharsets.UTF_8));
  if(c.getInt("schema")!=1||!"fiio-m6".equals(c.getString("device"))||c.getInt("revision")<1)throw new SecurityException("Wrong catalog");
  JSONArray a=c.getJSONArray("apps");java.util.HashSet<String> packages=new java.util.HashSet<>();if(a.length()>100)throw new SecurityException("Too many entries");
  for(int n=0;n<a.length();n++){JSONObject v=a.getJSONObject(n);if(!packages.add(v.getString("package"))||!validUrl(v.getString("url"))||v.getString("title").trim().isEmpty()||v.getString("title").length()>160||!v.getString("sha256").matches("[a-f0-9]{64}")||!v.getString("signerSha256").matches("[a-f0-9]{64}")||v.getInt("minSdk")>24||v.getInt("minSdk")<1||v.getInt("versionCode")<1||v.getLong("sizeBytes")<1||v.getLong("sizeBytes")>67108864L||!v.getString("package").matches("[a-zA-Z0-9_]+(\\.[a-zA-Z0-9_]+)+"))throw new SecurityException("Invalid entry");}
  return c;
 }
}
