param([string]$Root = 'research/results/final')
Add-Type -AssemblyName System.Drawing
$palette=@('#466175','#7B699A','#C68A36','#207D70')
function Brush($hex){ [Drawing.SolidBrush]::new([Drawing.ColorTranslator]::FromHtml($hex)) }
function Canvas($title,$subtitle) {
  $script:img=[Drawing.Bitmap]::new(1600,900)
  $script:g=[Drawing.Graphics]::FromImage($img)
  $g.Clear([Drawing.ColorTranslator]::FromHtml('#F6F8FA'))
  $g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='AntiAliasGridFit'
  T $title 62 45 37 '#152C3B'
  T $subtitle 64 110 18 '#466175'
}
function T($s,$x,$y,$size,$color='#152C3B'){
  $f=[Drawing.Font]::new('Segoe UI',[float]$size,[Drawing.GraphicsUnit]::Pixel)
  $br=Brush $color
  $g.DrawString([string]$s,$f,$br,[float]$x,[float]$y)
  $f.Dispose(); $br.Dispose()
}
function Box($x,$y,$w,$h,$color){
  if($w -le 0 -or $h -le 0){return}
  $br=Brush $color
  $g.FillRectangle($br,[float]$x,[float]$y,[float]$w,[float]$h)
  $br.Dispose()
}
function Save($name){
  $img.Save((Join-Path $Root "figures/$name.png"),[Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose();$img.Dispose()
}
function Bar($label,$v,$max,$row,$color,$display){
  $y=178+$row*67
  T $label 65 ($y+5) 22
  Box 440 $y 870 34 '#E4EBEF'
  Box 440 $y (870*$v/$max) 34 $color
  T $display 1320 ($y+3) 23
}

$totals=Import-Csv "$Root/results/resource-condition-totals.csv"
Canvas 'TerminalBench | official success by condition' 'GPT-6.2 Sol low | 10 core tasks and five exploratory tasks'
$groups=@('Sol core','Sol exploratory')
$i=0
foreach($group in $groups){
  T $group 65 (165+($i*70)) 20 '#466175'
  $i++
  $seq=if($group -eq 'Sol core'){@('raw','persona','length_matched','structured')}else{@('structured','enhanced','enhanced_length_matched')}
  foreach($c in $seq){
   $x=$totals | Where-Object {$_.cohort -eq $group -and $_.condition -eq $c}
   $name=switch ($c) {'structured' {'Generic structured'} 'length_matched' {'Length-matched'} 'enhanced_length_matched' {'Enhanced length-matched'} default {$c.Substring(0,1).ToUpper()+$c.Substring(1)}}
   $y=165+$i*70
   T $name 65 ($y+5) 23
   Box 465 $y 790 28 '#E4EBEF'
   Box 465 $y (790*[int]$x.completions/[int]$x.trials) 28 $palette[($i%4)]
   T "$($x.completions)/$($x.trials)" 1280 $y 24
   $i++
  }
}
Save 'terminalbench-success'

$exec=Import-Csv "$Root/results/execution-aggregates.csv"
Canvas 'Successful trials generally used fewer actions' 'JobBench: native artifact completion | TerminalBench: submission plus official verifier pass'
$i=0
foreach($cohort in ('Gemini Easy','Gemini Easy controls','Gemini Main','Sol original','Sol original controls','Sol exploratory')){
 $group=$exec | Where-Object cohort -EQ $cohort
 $y=173+$i*105
 T $cohort 65 ($y+15) 23
 $j=0
 foreach($row in $group){
   Box 410 ($y+$j*32) (770*[double]$row.median_actions/40) 24 $palette[$j*3]
   T "$($row.median_actions) actions (n=$($row.trials))" 1200 ($y+$j*32) 20
   $j++
 }
 $i++
}
T 'Gray = successful. Green = unsuccessful. Band length encodes median recorded model action slots.' 65 825 18
Save 'action-budget'

Canvas 'Most input tokens arrived after the first request' 'Common 0–100% scale | provider-reported input | later requests include repeated instructions and execution state'
$sets=@(@('Easy','raw','Easy raw (15)'),@('Easy','structured','Easy structured (15)'),@('Easy controls','persona','Easy persona (15)'),@('Easy controls','length_matched','Easy length-matched (15)'),@('Sol core','raw','Sol raw (10)'),@('Sol core','persona','Sol persona (10)'),@('Sol core','length_matched','Sol length-matched (10)'),@('Sol core','structured','Sol structured (10)'))
$i=0
foreach($s in $sets){
 $x=$totals | Where-Object {$_.cohort -eq $s[0] -and $_.condition -eq $s[1]}
 $y=172+$i*69
 $fraction=[double]$x.initial_input_tokens/[double]$x.input_tokens
 T $s[2] 65 ($y+3) 21
 Box 457 $y (730*$fraction) 30 $palette[2]
 Box (457+730*$fraction) $y (730*(1-$fraction)) 30 $palette[3]
 T ('{0:P2} initial | {1:N0} total tokens' -f $fraction,[double]$x.input_tokens) 1210 ($y+3) 17
 $i++
}
T 'Orange = initial request. Green = later requests. Bar lengths represent shares, with absolute totals at right.' 65 775 19
Save 'input-by-request-phase'
