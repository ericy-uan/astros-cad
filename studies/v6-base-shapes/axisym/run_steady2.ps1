# Validation at true length first, then the shapes and lip-state-sensitive cases on the medium and fine grids
. "$PSScriptRoot\lib.ps1"
$cs=@()
foreach($f in 1.5,1.0){ foreach($L in 64,111,128){ $cs+=Set-SteadyReal (New-Case "flat_LD$('{0:F2}' -f ($L/64))" 'steps' @(0,32) @(0,0) '' 12.5 $f $L) } }
$cs+=Set-Steady (Get-ShapeCase 'C2' '' 12.5 1.5); $cs+=Set-Steady (Get-ShapeCase 'C2' '')
$cs+=Set-Steady (Get-CupCase 'cup_t1.2' -4 0 1.2 ''); $cs+=Set-Steady (Get-ShapeCase 'C1' ''); $cs+=Set-Steady (Get-ShapeCase 'C4' '')
$cs+=Set-Steady (Get-CupCase 'cup_t3' -4 0 3 '')
foreach($d in 1,2,3){ $cs+=Set-Steady (Get-CupCase "cup_d$d" (-$d) 0 1.8 '') }; $cs+=Set-Steady (Get-CupCase 'cup_d6' -4 2 1.8 '')
foreach($s in 'C6','C7','C5','K3','K1','K2'){ $cs+=Set-Steady (Get-ShapeCase $s '') }
$cs+=Set-Steady (Get-CupCase 'cup_t1.2' -4 0 1.2 '' 12.5 (2/3)); $cs+=Set-Steady (Get-ShapeCase 'C2' '' 12.5 (2/3)); $cs+=Set-Steady (Get-ShapeCase 'C1' '' 12.5 (2/3))
Invoke-Queue $cs 3
