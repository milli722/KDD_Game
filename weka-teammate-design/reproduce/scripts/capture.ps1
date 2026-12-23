# 從 stdin 讀「輸出檔|視窗標題開頭」，擷取指定程序的真實視窗（含標題列，不受遮擋影響）
param([int]$TargetPid)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Drawing; using System.Runtime.InteropServices;
public class Cap { delegate bool P(IntPtr h, IntPtr l);
 [DllImport("user32.dll")] static extern bool EnumWindows(P p, IntPtr l);
 [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
 [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
 [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
 [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int a, out R r, int n);
 [DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h, out R r);
 [DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h, IntPtr d, uint f);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 public struct R { public int L,T,Rt,B; }
 public static string Go(int pid, string title, string file) { IntPtr f=IntPtr.Zero;
  EnumWindows((h,l)=>{ uint p; GetWindowThreadProcessId(h,out p); if(p==pid&&IsWindowVisible(h)){ var s=new StringBuilder(300); GetWindowText(h,s,300); if(s.ToString().StartsWith(title)){f=h;return false;} } return true; },IntPtr.Zero);
  if(f==IntPtr.Zero) return "NOTFOUND "+title; R w,v; GetWindowRect(f,out w); DwmGetWindowAttribute(f,9,out v,16);
  using(var b=new Bitmap(w.Rt-w.L,w.B-w.T)){ using(var g=Graphics.FromImage(b)){ var d=g.GetHdc(); PrintWindow(f,d,2); g.ReleaseHdc(d);} 
   using(var c=b.Clone(new Rectangle(v.L-w.L,v.T-w.T,v.Rt-v.L,v.B-v.T),b.PixelFormat)) c.Save(file); } return "OK"; } }
"@ -ReferencedAssemblies System.Drawing
[void][Cap]::SetProcessDPIAware(); [Console]::Out.WriteLine("READY")
while (($l = [Console]::In.ReadLine()) -ne $null) { $a = $l.Split('|'); [Console]::Out.WriteLine([Cap]::Go($TargetPid, $a[1], $a[0])) }
