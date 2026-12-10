param([int]$ProcId, [string]$Out)
Add-Type -AssemblyName System.Drawing
if (-not ("WCap2" -as [type])) {
Add-Type @'
using System; using System.Runtime.InteropServices;
public class WCap2 {
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
[DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr dc, uint f);
[DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool r);
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
public struct RECT { public int L,T,R,B; } }
'@ }
[void][WCap2]::SetProcessDPIAware()
$hw=(Get-Process -Id $ProcId).MainWindowHandle
# never bring the window forward: the user may be typing elsewhere
[void][WCap2]::ShowWindow($hw,4); [void][WCap2]::MoveWindow($hw,0,0,3840,2160,$true); Start-Sleep -Milliseconds 2500
$r=New-Object WCap2+RECT; [void][WCap2]::GetWindowRect($hw,[ref]$r); $w=$r.R-$r.L; $h=$r.B-$r.T
$bmp=New-Object System.Drawing.Bitmap $w,$h; $g=[System.Drawing.Graphics]::FromImage($bmp); $dc=$g.GetHdc()
[void][WCap2]::PrintWindow($hw,$dc,2); $g.ReleaseHdc($dc)
$bmp.Save($Out); "${w}x${h} -> $Out"
