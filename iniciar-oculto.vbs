' Arranca la API sin mostrar ninguna ventana.
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
CreateObject("WScript.Shell").Run """" & carpeta & "\iniciar-luces.bat""", 0, False
