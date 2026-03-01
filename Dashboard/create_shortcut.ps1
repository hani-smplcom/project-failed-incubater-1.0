$WshShell = New-Object -comObject WScript.Shell
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$Shortcut = $WshShell.CreateShortcut("$DesktopPath\JARVIS.lnk")
$Shortcut.TargetPath = "D:\Antigravity\Sovereign_Incubator_UI\frontend\node_modules\electron\dist\electron.exe"
$Shortcut.Arguments = "D:\Antigravity\Sovereign_Incubator_UI\frontend"
$Shortcut.WorkingDirectory = "D:\Antigravity\Sovereign_Incubator_UI\frontend"
$Shortcut.Save()
Write-Host "Shortcut created at $DesktopPath\JARVIS.lnk"
