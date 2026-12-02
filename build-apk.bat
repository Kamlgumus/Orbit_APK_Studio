@echo off
setlocal
if "%~1"=="" (
  echo Kullanim: build-apk.bat proje.zip
  echo APK uretmek icin Android Studio, JDK 17, Android SDK ve Gradle Wrapper gerekir.
  pause
  exit /b 2
)
python "%~dp0build_android.py" "%~1"
if errorlevel 1 pause
