# Loads the solver (compiled in memory by PowerShell 7) and builds cases from the read-only shapes.json
$ErrorActionPreference='Stop'
$here=Split-Path -Parent $PSCommandPath
$env:DOTNET_gcServer='0'
Add-Type -Path "$here\Axisym.cs" -CompilerOptions '-optimize+','-nowarn:1701,1702,0168,0219,0414'
$contract=Get-Content "$here\..\shapes.json" -Raw | ConvertFrom-Json
function Get-Sphere($h,$rim,$n=400){ $rad=(32*32+$h*$h)/(2*$h); $zc=$rim+$h-$rad; $pr=@();$pz=@(); for($i=0;$i -le $n;$i++){ $x=32.0*[math]::Sin([math]::PI/2*$i/$n); $pr+=$x; $pz+=$zc+[math]::Sqrt([math]::Max(0,$rad*$rad-$x*$x)) }; ,@($pr,$pz) }
function New-Case($id,$kind,$pr,$pz,$note,$U=12.5,$f=1.0,$L=111.0,$arc=0.0,$model='SSTKL',$maxIt=6000){
  $c=[Axi.Case]::new(); $c.id=$id;$c.kind=$kind;$c.pr=[double[]]$pr;$c.pz=[double[]]$pz;$c.note=$note;$c.U=$U;$c.Re=$U*0.064/1.5e-5;$c.f=$f;$c.L=$L;$c.arc=$arc;$c.model=$model;$c.maxIt=$maxIt; $c }
function Get-ShapeCase($id,$note,$U=12.5,$f=1.0,$model='SSTKL',$maxIt=6000){
  $s=$contract.shapes | Where-Object id -eq $id
  if($s.arc_edge_radius){ return New-Case $id 'arc' @(0,32) @(0,0) $note $U $f 111 $s.arc_edge_radius $model $maxIt }
  if($s.spherical_dish_depth){ $rim=if($null -ne $s.rim_z){$s.rim_z}else{-4}; $q=Get-Sphere $s.spherical_dish_depth $rim; $kd=if($s.spherical_dish_depth -gt 10){'stair'}else{'shear'}; return New-Case $id $kd $q[0] $q[1] $note $U $f 111 0 $model $maxIt }
  $pr=@($s.profile|%{$_[0]});$pz=@($s.profile|%{$_[1]}); $kd='steps'; for($i=1;$i -lt $pr.Count;$i++){ if($pr[$i] -ne $pr[$i-1] -and $pz[$i] -ne $pz[$i-1]){$kd='shear'} }
  New-Case $id $kd $pr $pz $note $U $f 111 0 $model $maxIt }
function Get-CupCase($id,$rim,$floor,$t,$note,$U=12.5,$f=1.0,$model='SSTKL'){ if($rim -eq $floor){ return New-Case $id 'steps' @(0,32) @($floor,$floor) $note $U $f 111 0 $model }; New-Case $id 'steps' @(0,(32-$t),(32-$t),32) @($floor,$floor,$rim,$rim) $note $U $f 111 0 $model }
# --- run modes ---
# urans: time-accurate, real 111 mm body, averaged 40..120 D/U.   steadyL: damped to steady, body lengthened so the wake cannot shed (isolates the base face)
function Set-Urans($c,$steps=2200){ $c.note='urans';$c.au=0.85;$c.ak=0.85;$c.apr=1;$c.dt=3.2;$c.nOut=4;$c.nStep=$steps;$c.tStart=3200; $c }
function Set-Steady($c,$chi=1,$del=1,$steps=700){ $c.note='steadyL';$c.L=640;$c.au=0.85;$c.ak=0.85;$c.apr=1;$c.dt=12.8;$c.nOut=3;$c.chi=$chi;$c.del=$del;$c.nStep=$steps;$c.tStart=12.8*($steps-100); $c }
function Invoke-Queue($cs,$threads,$csv="$here\results.csv",$log="$here\run.log"){ $done=@{}; if(Test-Path $csv){ Import-Csv $csv | ?{$_.Cd_total -ne 'NaN'} | %{ $done["$($_.group)|$($_.id)|$([double]$_.U_m_s)|$('{0:F3}' -f [double]$_.grid_factor)|$($_.model)"]=1 } }
  $todo=@($cs | ?{ -not $done["$($_.note)|$($_.id)|$($_.U)|$('{0:F3}' -f $_.f)|$($_.model)"] }); if($todo.Count){ [Axi.Batch]::Run([Axi.Case[]]$todo,$threads,$csv,$log) } }



function Set-SteadyReal($c){ $len=$c.L; $c=Set-Steady $c; $c.L=$len; $c.note='steady_real_length'; $c }
