@echo off
rem Kurulum.exe dosyasini yeniden derler (Windows icindeki .NET Framework derleyicisi ile).
set CSC=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe
"%CSC%" /nologo /target:winexe /codepage:65001 /optimize /out:"%~dp0..\..\Kurulum.exe" /win32icon:"%~dp0..\logo.ico" /win32manifest:"%~dp0Kurulum.manifest" /resource:"%~dp0logo.png",logo.png /r:System.Windows.Forms.dll /r:System.Drawing.dll "%~dp0Kurulum.cs"