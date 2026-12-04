param([string]$Out, [string]$Click = '', [string]$Hover = '', [string]$Key = '', [int]$Wait = 2, [int]$ImgW = 1600)
# Drive the Sailaway III window for testing: optional click (in screenshot coordinates)
# or key press, then capture the window to $Out (scaled to $ImgW wide).
Add-Type -AssemblyName System.Drawing, System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class GW {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
  [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; }
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint f, uint dx, uint dy, uint d, UIntPtr e);
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
}
"@
[GW]::SetProcessDPIAware() | Out-Null
$p = Get-Process | Where-Object { $_.ProcessName -like 'Sailaway III*' -and $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $p) { "no game window"; exit 1 }
$h = $p.MainWindowHandle
if ([GW]::IsIconic($h)) { [GW]::ShowWindow($h, 9) | Out-Null; Start-Sleep -Milliseconds 800 }
if ([GW]::GetForegroundWindow() -ne $h) {
  [GW]::keybd_event(0x12, 0, 0, [UIntPtr]::Zero); [GW]::keybd_event(0x12, 0, 2, [UIntPtr]::Zero)
  [GW]::SetForegroundWindow($h) | Out-Null
  Start-Sleep -Milliseconds 700
}
if ([GW]::GetForegroundWindow() -ne $h) { "game window is not in front - no input sent"; exit 2 }
$r = New-Object GW+RECT
[GW]::GetClientRect($h, [ref]$r) | Out-Null
$o = New-Object GW+POINT
[GW]::ClientToScreen($h, [ref]$o) | Out-Null
$w = $r.R; $hh = $r.B
$scale = $w / $ImgW
if ($Click) {
  # several clicks may be given as "x,y;x,y" (screenshot coordinates), ~1.3 s apart
  foreach ($c in $Click.Split(';')) {
    if ([GW]::GetForegroundWindow() -ne $h) { "game window lost focus - stopped clicking"; exit 2 }
    $xy = $c.Split(',')
    $sx =[int]($o.X + [double]$xy[0] * $scale); $sy = [int]($o.Y + [double]$xy[1] * $scale)
    [GW]::SetCursorPos($sx, $sy) | Out-Null
    Start-Sleep -Milliseconds 300
    [GW]::mouse_event(2, 0, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 80
    [GW]::mouse_event(4, 0, 0, 0, [UIntPtr]::Zero)
    Start-Sleep -Milliseconds 1000
  }
}
if ($Hover) {
  # move the pointer only (no click), in screenshot coordinates
  $xy = $Hover.Split(',')
  [GW]::SetCursorPos([int]($o.X + [double]$xy[0] * $scale), [int]($o.Y + [double]$xy[1] * $scale)) | Out-Null
  Start-Sleep -Milliseconds 300
  [GW]::mouse_event(1, 2, 2, 0, [UIntPtr]::Zero)
}
if ($Key) {
  $vk = switch ($Key) { 'esc' { 0x1B } 'enter' { 0x0D } 'tab' { 0x09 } default { 0 } }
  if ($vk) { [GW]::keybd_event($vk, 0, 0, [UIntPtr]::Zero); Start-Sleep -Milliseconds 80; [GW]::keybd_event($vk, 0, 2, [UIntPtr]::Zero) }
}
Start-Sleep -Seconds $Wait
$bmp = New-Object System.Drawing.Bitmap $w, $hh
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen($o.X, $o.Y, 0, 0, (New-Object System.Drawing.Size $w, $hh))
$nh = [int]($hh / $scale)
$small = New-Object System.Drawing.Bitmap $ImgW, $nh
$g2 = [System.Drawing.Graphics]::FromImage($small)
$g2.InterpolationMode = 'HighQualityBicubic'
$g2.DrawImage($bmp, 0, 0, $ImgW, $nh)
$small.Save($Out, [System.Drawing.Imaging.ImageFormat]::Png)
$g2.Dispose(); $small.Dispose(); $g.Dispose(); $bmp.Dispose()
"client ${w}x${hh} -> ${ImgW}x${nh} fg=$([GW]::GetForegroundWindow() -eq $h) responding=$($p.Responding)"
