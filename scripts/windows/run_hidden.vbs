Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName)))  ' repo root (scripts\windows\..\..)
pythonExe = scriptDir & "\.venv\Scripts\pythonw.exe"
cmd = Chr(34) & pythonExe & Chr(34) & " -m fast_translate"
WshShell.CurrentDirectory = scriptDir
WshShell.Run cmd, 0, False
