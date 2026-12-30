# Best practical shape at other speeds, then every shape at the true body length (top face and side-flow reattachment)
. "$PSScriptRoot\lib.ps1"
$cs=@(); foreach($U in 10,15){ $cs+=Set-Steady (Get-ShapeCase 'C2' '' $U 1.5) }
foreach($s in 'C2','C3','C1','C4','K3','C7','C5','C6','K1','K2'){ $cs+=Set-SteadyReal (Get-ShapeCase $s '') }
$cs+=Set-SteadyReal (Get-CupCase 'cup_t1.2' -4 0 1.2 '')
Invoke-Queue $cs 3
