$d = "PROJECT\les3d"; $ud = "TEMP\les3d-chrome"
# Supervisor: keeps this study's own server and headless Chrome alive; stops when STOP exists
while (-not (Test-Path "$d\STOP")) {
  $p = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? { $_.CommandLine -match 'les3d.server\.py' }
  if (-not $p) { Start-Process "python" -ArgumentList '-u',"`"$d\server.py`"",'8973' -WindowStyle Hidden; Start-Sleep 2 }
  $c = Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | ? { $_.CommandLine -match 'les3d-chrome' }
  if (-not $c) { Add-Content "$d\supervisor.txt" "$(Get-Date) launch chrome"
    Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList "--user-data-dir=$ud",'--headless=new','--enable-unsafe-webgpu','--force-high-performance-gpu','--enable-dawn-features=disable_robustness','--no-first-run','--no-default-browser-check','--disable-background-timer-throttling','--disable-renderer-backgrounding','http://127.0.0.1:8973/' }
  Start-Sleep 15 }
Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | ? { $_.CommandLine -match 'les3d-chrome' } | % { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? { $_.CommandLine -match 'les3d.server\.py' } | % { Stop-Process -Id $_.ProcessId -Force }
