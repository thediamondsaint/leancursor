param([switch]$SelfTest)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$form = New-Object Windows.Forms.Form
$form.Text = 'LeanCursor Sandbox'
$form.ClientSize = New-Object Drawing.Size(580,245)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.KeyPreview = $true
function Add-Control($kind,[string]$name,[int]$x,[int]$y,[int]$w,[int]$h){
  $c = New-Object ("Windows.Forms."+$kind)
  $c.AccessibleName = $name
  $c.SetBounds($x,$y,$w,$h)
  $form.Controls.Add($c)
  return $c
}
$label = Add-Control Label 'Instructions' 20 18 530 40
$label.Text = 'Test only: click Enable typing, then enter test complete.'
$button = Add-Control Button 'Enable typing' 20 68 170 38
$button.Text = 'Enable typing'
$entry = Add-Control TextBox 'Test text' 20 125 520 29
$entry.MaxLength = 32
$entry.Enabled = $false
$status = Add-Control Label 'Verification status' 20 170 530 40
$status.Text = 'Ready: click not yet recorded.'
$state = [pscustomobject]@{clicked=$false; exact=$false}
$button.Add_Click({
  $state.clicked = $true
  $entry.Enabled = $true
  $status.Text = 'Click verified. Waiting for the test phrase.'
  [void]$entry.Focus()
})
$entry.Add_TextChanged({
  $state.exact = $state.clicked -and $entry.Text -ceq 'test complete'
  if($state.exact){$status.Text='PASS: click and exact text verified.'}
  elseif($state.clicked){$status.Text='Click verified. Waiting for the test phrase.'}
})
$form.Add_KeyDown({
 param($sender,$eventArgs)
 if($eventArgs.KeyCode -eq [Windows.Forms.Keys]::Escape){$eventArgs.SuppressKeyPress=$true;$form.Close()}
})
if($SelfTest){
  $form.Show()
  [Windows.Forms.Application]::DoEvents()
  if($entry.Enabled -or $state.exact){throw 'Entry must start locked'}
  $button.PerformClick()
  if(!$entry.Enabled -or !$state.clicked){throw 'Click must unlock entry'}
  $entry.Text = 'test completed'
  if($state.exact){throw 'Wrong phrase must not pass'}
  $entry.Text = 'test complete'
  if(!$state.exact -or $status.Text -notlike 'PASS:*'){throw 'Expected exact phrase verification'}
  $form.Close()
  'PASS: sandbox starts locked, click enables entry, and only exact text passes.'
}else{
  [void]$form.ShowDialog()
}
