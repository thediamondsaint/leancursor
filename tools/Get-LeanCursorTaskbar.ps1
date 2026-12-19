[CmdletBinding()]
param(
  [ValidateRange(320,3840)][int]$MaxWidth = 1280,
  [switch]$InspectOnly,
  [switch]$SelfTest
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
if (-not ('LeanCursorTaskbarCapture.Native' -as [type])) {
  Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
namespace LeanCursorTaskbarCapture {
  public static class Native {
    [StructLayout(LayoutKind.Sequential)] public struct Rect { public int Left, Top, Right, Bottom; }
    [StructLayout(LayoutKind.Sequential)] public struct Point {
      public int X, Y;
      public Point(int x, int y) { X=x; Y=y; }
    }
    [DllImport("user32.dll")] public static extern IntPtr SetThreadDpiAwarenessContext(IntPtr context);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindow(string cls,string name);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr window);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr window,out Rect rect);
    [DllImport("user32.dll")] public static extern IntPtr WindowFromPoint(Point point);
    [DllImport("user32.dll")] public static extern IntPtr GetAncestor(IntPtr window,uint flags);
    [DllImport("user32.dll")] public static extern int GetSystemMetrics(int index);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetClassName(IntPtr window, System.Text.StringBuilder buffer, int count);
  }
}
'@
}
function Get-OutputSize([int]$w,[int]$height,[int]$max) {
  $ow = [Math]::Min($w,$max)
  $oh = [Math]::Max(1,[int][Math]::Round($height*$ow/$w))
  return New-Object Drawing.Size($ow,$oh)
}
if($SelfTest){
  $size=Get-OutputSize 1920 48 1280
  if($size.Width -ne 1280 -or $size.Height -ne 32){throw 'Wrong scaled bounds'}
  $smallSize=Get-OutputSize 640 48 1280
  if($smallSize.Width -ne 640 -or $smallSize.Height -ne 48){throw 'Unexpected upscaling'}
  $testImage=New-Object Drawing.Bitmap($size.Width,$size.Height,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
  $testBytes=New-Object IO.MemoryStream
  try{
    $testImage.SetPixel(10,10,[Drawing.Color]::Cyan)
    $testImage.Save($testBytes,[Drawing.Imaging.ImageFormat]::Png)
    $testBytes.Position=0
    $decoded=[Drawing.Image]::FromStream($testBytes)
    try{if($decoded.Width -ne 1280 -or $decoded.Height -ne 32){throw 'PNG dimensions do not match'}}finally{$decoded.Dispose()}
    'PASS: aspect ratio, no upscaling, and PNG encoding; no desktop pixels read.'
  }finally{$testBytes.Dispose();$testImage.Dispose()}
  return
}
$n = [LeanCursorTaskbarCapture.Native]
$previous = $n::SetThreadDpiAwarenessContext([IntPtr](-4))
if ($previous -eq [IntPtr]::Zero) { throw 'Cannot safely establish physical-pixel coordinates.' }
$raw = $small = $g = $scaled = $stream = $null
try {
  $h = $n::FindWindow('Shell_TrayWnd', $null)
  $r = New-Object LeanCursorTaskbarCapture.Native+Rect
  if ($h -eq [IntPtr]::Zero -or !$n::IsWindowVisible($h) -or !$n::GetWindowRect($h,[ref]$r)) {
    throw 'No visible primary Windows taskbar. No screenshot taken.'
  }
  $w = $r.Right-$r.Left
  $height = $r.Bottom-$r.Top
  $vx = $n::GetSystemMetrics(76); $vy = $n::GetSystemMetrics(77)
  $vr = $vx+$n::GetSystemMetrics(78); $vb = $vy+$n::GetSystemMetrics(79)
  if ($w -lt 20 -or $height -lt 20 -or $w*$height -gt 2400000 -or
      [Math]::Min($w,$height) -gt 250 -or $r.Left -lt $vx -or $r.Top -lt $vy -or
      $r.Right -gt $vr -or $r.Bottom -gt $vb) {
    throw 'Taskbar is off-screen, collapsed, or outside expected dimensions. No screenshot taken.'
  }
  function Assert-TaskbarPoints {
    # Reject visible overlays at sampled positions; screen compositing cannot prove every pixel unobstructed.
    foreach($fx in @(0.05,0.25,0.50,0.75,0.95)) {
      foreach($fy in @(0.20,0.50,0.80)) {
        $point = New-Object LeanCursorTaskbarCapture.Native+Point([int]($r.Left+$w*$fx),[int]($r.Top+$height*$fy))
        $top = $n::WindowFromPoint($point)
        if($top -ne $h -and $n::GetAncestor($top,2) -ne $h) {
          $name = New-Object Text.StringBuilder(256)
          [void]$n::GetClassName($n::GetAncestor($top,2),$name,256)
          if($name.ToString() -eq 'LockScreenBackstopFrame'){throw 'Windows lock screen covers the taskbar. Unlock the Dell before capture.'}
          throw 'The taskbar is covered or not fully shown at a sampled point. Capture stopped.'
        }
      }
    }
  }
  Assert-TaskbarPoints
  $size = Get-OutputSize $w $height $MaxWidth
  $ow = $size.Width
  $oh = [Math]::Max(1,[int][Math]::Round($height*$ow/$w))
  $meta = [ordered]@{scope='primary_taskbar';x=$r.Left;y=$r.Top;capture_width=$w;capture_height=$height;width=$ow;height=$oh;output=$null;bytes=0}
  if (!$InspectOnly) {
    $raw = New-Object Drawing.Bitmap($w,$height,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
    $g = [Drawing.Graphics]::FromImage($raw)
    $g.CopyFromScreen($r.Left,$r.Top,0,0,(New-Object Drawing.Size($w,$height)),[Drawing.CopyPixelOperation]::SourceCopy)
    Assert-TaskbarPoints
    $check = New-Object LeanCursorTaskbarCapture.Native+Rect
    if (!$n::GetWindowRect($h,[ref]$check) -or $check.Left -ne $r.Left -or $check.Top -ne $r.Top -or
        $check.Right -ne $r.Right -or $check.Bottom -ne $r.Bottom) { throw 'Taskbar moved while capturing. Image discarded.' }
    $bitmap = $raw
    if($ow -ne $w){
      $small = New-Object Drawing.Bitmap($ow,$oh,[Drawing.Imaging.PixelFormat]::Format24bppRgb)
      $scaled = [Drawing.Graphics]::FromImage($small)
      $scaled.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
      $scaled.DrawImage($raw,0,0,$ow,$oh)
      $bitmap = $small
    }
    $stream = New-Object IO.MemoryStream
    $bitmap.Save($stream,[Drawing.Imaging.ImageFormat]::Png)
    $path = Join-Path ([IO.Path]::GetTempPath()) ('LeanCursor-Taskbar-'+[Guid]::NewGuid().ToString('N')+'.png')
    $bytes = $stream.ToArray()
    [IO.File]::WriteAllBytes($path,$bytes)
    $meta.output=$path
    $meta.bytes=$bytes.Length
  }
  [pscustomobject]$meta | ConvertTo-Json -Compress
} finally {
  foreach($item in @($stream,$scaled,$g,$small,$raw)){if($null -ne $item){$item.Dispose()}}
  [void]$n::SetThreadDpiAwarenessContext($previous)
}