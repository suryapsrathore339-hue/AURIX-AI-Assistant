Set fs = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
root = fs.GetParentFolderName(fs.GetParentFolderName(WScript.ScriptFullName))
sh.CurrentDirectory = root
sh.Run Chr(34) & root & "\.venv\Scripts\pythonw.exe" & Chr(34) & " -m aurix.desktop", 0, False
