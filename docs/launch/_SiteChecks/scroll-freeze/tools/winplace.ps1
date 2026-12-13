# Places the test browser's windows (those of the given process ids): maximised and kept on
# top, or a given size at the top left and kept on top. Touches no other program's window.
param([string]$Pids, [string]$Mode = "max", [int]$W = 960, [int]$H = 1032, [int]$X = 0)
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text; using System.Collections.Generic;
public class Win {
  public delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowTextLength(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint f);
  public static List<IntPtr> Find(HashSet<uint> pids) {
    var found = new List<IntPtr>();
    EnumWindows((h, l) => { uint p; GetWindowThreadProcessId(h, out p); if (pids.Contains(p) && IsWindowVisible(h) && GetWindowTextLength(h) > 0) found.Add(h); return true; }, IntPtr.Zero);
    return found;
  }
}
"@
$set = New-Object 'System.Collections.Generic.HashSet[uint32]'
foreach ($p in ($Pids -split ',')) { if ($p) { [void]$set.Add([uint32]$p) } }
$wins = [Win]::Find($set)
foreach ($h in $wins) {
  if ($Mode -eq 'max') {
    [void][Win]::ShowWindow($h, 3)
    [void][Win]::SetWindowPos($h, [IntPtr](-1), 0, 0, 0, 0, 0x43)
  } else {
    [void][Win]::ShowWindow($h, 9)
    [void][Win]::SetWindowPos($h, [IntPtr](-1), $X, 0, $W, $H, 0x40)
  }
}
"windows placed: $($wins.Count)"
