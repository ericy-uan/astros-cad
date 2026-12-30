# Damped-steady, lengthened body, 700 steps for every case: paired base-face comparison, grid study, depth, skirt and speed sweeps
. "$PSScriptRoot\lib.ps1"
$cs=@(); $rest='C1','C4','K3','C7','C5','K1','K2','C6'
foreach($f in 1.5,1.0){ foreach($s in 'B0','C3','C2'){ $cs+=Set-Steady (Get-ShapeCase $s '' 12.5 $f) } }
foreach($s in $rest){ $cs+=Set-Steady (Get-ShapeCase $s '' 12.5 1.5) }
foreach($d in 1,2,3){ $cs+=Set-Steady (Get-CupCase "cup_d$d" (-$d) 0 1.8 '' 12.5 1.5) }
$cs+=Set-Steady (Get-CupCase 'cup_d6' -4 2 1.8 '' 12.5 1.5)
$cs+=Set-Steady (Get-CupCase 'cup_t1.2' -4 0 1.2 '' 12.5 1.5); $cs+=Set-Steady (Get-CupCase 'cup_t3' -4 0 3 '' 12.5 1.5)
foreach($s in 'B0','C3'){ $cs+=Set-Steady (Get-ShapeCase $s '' 12.5 (2/3)) }
foreach($s in 'B0','C3'){ foreach($U in 10,15){ $cs+=Set-Steady (Get-ShapeCase $s '' $U 1.5) } }
foreach($s in 'B0','C3'){ $cs+=Set-Steady (Get-ShapeCase $s '' 12.5 1.5 'SST') }
Invoke-Queue $cs 3
