# Every second: how much of the graphics chip's 3D engine each process used, one JSON line
# per sample ({"t": epoch ms at the sample's end, "p": {pid: percent}}). Reads Windows'
# performance counters only.
param([string]$Out)
while ($true) {
  try {
    $s = Get-Counter '\GPU Engine(*engtype_3D)\Utilization Percentage' -SampleInterval 1 -MaxSamples 1 -ErrorAction Stop
    $t = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
    $by = @{}
    foreach ($c in $s.CounterSamples) {
      if ($c.InstanceName -match 'pid_(\d+)_') { $p = $Matches[1]; $by[$p] = [double]$by[$p] + $c.CookedValue }
    }
    $parts = ($by.GetEnumerator() | Where-Object { $_.Value -gt 0.05 } | ForEach-Object { '"' + $_.Key + '":' + [math]::Round($_.Value, 2) }) -join ','
    Add-Content -Path $Out -Value ('{"t":' + $t + ',"p":{' + $parts + '}}')
  } catch {
    Start-Sleep -Milliseconds 200
  }
}
