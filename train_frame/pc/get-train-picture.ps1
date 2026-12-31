<#
Gets the newest train picture for a Windows computer.
  .\get-train-picture.ps1 -Server http://homeassistant.local:8765 -Size 1920x1080            one time
  .\get-train-picture.ps1 -Server http://homeassistant.local:8765 -Size 1920x1080 -Install   each 30 minutes
  ... -Token ...    if Train Frame requires its access token. The script saves the token in your AppData folder.
                    You give it one time.
  ... -Size k7m2qz4a    one computer in the list of Train Frame: its "Name of the picture for the scripts"
  .\get-train-picture.ps1 -Remove                                                            stops it
#>
param(
    [ValidatePattern('^https?://[A-Za-z0-9.:_-]+/?$')][string]$Server = 'http://homeassistant.local:8765',
    [ValidatePattern('^((1920x1080|1080x1920|2560x1440|1440x2560)|[a-z0-9]{8,12})$')][string]$Size = '1920x1080',
    [ValidatePattern('^[A-Za-z0-9_-]*$')][string]$Token = '',
    [switch]$Install,
    [switch]$Remove
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$task = 'TrainFramePicture'
$folderName = if ($Size -match '^\d{4}x\d{4}$') { 'screen' } else { 'frame' }     # not a size: the name of a picture in Train Frame
$tokenFile = Join-Path $env:APPDATA 'TrainFrame\token.txt'

if ($Remove) {
    Unregister-ScheduledTask -TaskName $task -Confirm:$false -ErrorAction SilentlyContinue
    if (Test-Path $tokenFile) { Remove-Item $tokenFile }
    Write-Host 'The task is removed. The pictures stay in the folder.'
    exit 0
}

$folder = Join-Path ([Environment]::GetFolderPath('MyPictures')) 'TrainFrame'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
if ($Token) {
    New-Item -ItemType Directory -Force -Path (Split-Path $tokenFile) | Out-Null
    Set-Content -Path $tokenFile -Value $Token -Encoding ASCII
}
$headers = @{}
if (Test-Path $tokenFile) { $headers['Authorization'] = 'Bearer ' + (Get-Content -Path $tokenFile -TotalCount 1).Trim() }
$new = Join-Path $env:TEMP ('train-' + [guid]::NewGuid().ToString('N') + '.png')
try {
    Invoke-WebRequest -UseBasicParsing -TimeoutSec 60 -Headers $headers -Uri ($Server.TrimEnd('/') + "/$folderName/$Size.png") -OutFile $new
    $b = [IO.File]::ReadAllBytes($new)
    if ($b.Length -lt 8 -or $b[0] -ne 0x89 -or $b[1] -ne 0x50 -or $b[2] -ne 0x4E -or $b[3] -ne 0x47) {
        throw 'The server did not send a picture. The old picture stays.'
    }
    # One file, so the screen saver shows no old times.
    Move-Item -Force -Path $new -Destination (Join-Path $folder 'train.png')
    Write-Host "Saved: $folder\train.png"
}
finally {
    if (Test-Path $new) { Remove-Item $new }
}

if ($Install) {
    # RemoteSigned is for this one task only. It does not change the policy of the computer.
    $arg = "-NoProfile -WindowStyle Hidden -ExecutionPolicy RemoteSigned -File `"$PSCommandPath`" -Server $Server -Size $Size"
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arg
    $start = (Get-Date).Date.AddMinutes(1)
    $trigger = New-ScheduledTaskTrigger -Once -At $start -RepetitionInterval (New-TimeSpan -Minutes 30)
    $set = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 5)
    Register-ScheduledTask -TaskName $task -Action $action -Trigger $trigger -Settings $set -Force | Out-Null
    Write-Host 'The computer now gets a new picture each 30 minutes.'
}
