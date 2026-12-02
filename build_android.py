#!/usr/bin/env python3
"""Extract a trusted Android-project ZIP safely and build its debug APK."""
from __future__ import annotations
import os, shutil, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath

MAX_FILES = 50_000
MAX_UNPACKED = 1_500_000_000
ROOT = Path(__file__).resolve().parent
WORK = ROOT / ".orbit-build-work"
OUT = ROOT / "dist"

def fail(message: str, code: int = 2) -> None:
    print(f"HATA: {message}", file=sys.stderr)
    raise SystemExit(code)

def main() -> None:
    if len(sys.argv) != 2:
        fail("Kullanım: python build_android.py <android-proje.zip>")
    archive = Path(sys.argv[1]).expanduser().resolve()
    if not archive.is_file() or archive.suffix.lower() != ".zip":
        fail("Geçerli bir .zip dosyası ver.")
    if WORK.exists(): shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    try:
        with zipfile.ZipFile(archive) as zf:
            items = zf.infolist()
            if len(items) > MAX_FILES: fail("Arşiv 50.000 girdiden fazla; güvenlik sınırı.")
            total = sum(x.file_size for x in items)
            if total > MAX_UNPACKED: fail("Açılmış arşiv boyutu 1.5 GB sınırını aşıyor.")
            for info in items:
                name = info.filename.replace("\\", "/")
                path = PurePosixPath(name)
                if path.is_absolute() or ".." in path.parts or not path.parts:
                    fail(f"Güvensiz dosya yolu: {info.filename}")
                target = (WORK / Path(*path.parts)).resolve()
                if WORK.resolve() not in target.parents and target != WORK.resolve():
                    fail(f"Arşiv dışına çıkan yol reddedildi: {info.filename}")
            zf.extractall(WORK)
    except zipfile.BadZipFile:
        fail("ZIP arşivi bozuk veya okunamıyor.")
    manifests = list(WORK.rglob("AndroidManifest.xml"))
    projects = [p.parent.parent.parent for p in manifests if p.parent.name == "main" and p.parent.parent.name == "src"]
    roots = []
    for base in [WORK, *WORK.iterdir()]:
        if base.is_dir() and ((base / "settings.gradle").exists() or (base / "settings.gradle.kts").exists()):
            roots.append(base)
    roots = list(dict.fromkeys(roots))
    if not roots:
        fail("Android Gradle projesi bulunamadı. Android Studio kaynak projesi ZIP'i gerekir; rastgele/web ZIP'i APK olmaz.")
    if len(roots) > 1:
        fail("ZIP içinde birden fazla bağımsız Gradle proje kökü bulundu; tek projeyi ayrı ZIP olarak ver.")
    project = roots[0]
    gradle = project / ("gradlew.bat" if os.name == "nt" else "gradlew")
    if not gradle.exists():
        gradle = shutil.which("gradle")
        if not gradle: fail("Gradle Wrapper veya sistem Gradle yok. Android Studio/JDK 17/SDK kur veya projeye wrapper ekle.")
        command = [gradle, "assembleDebug", "--stacktrace"]
    elif os.name == "nt":
        command = ["cmd", "/c", str(gradle), "assembleDebug", "--stacktrace"]
    else:
        command = ["bash", str(gradle), "assembleDebug", "--stacktrace"]
    print(f"Proje: {project}\nDerleme başlıyor: {' '.join(command)}")
    result = subprocess.run(command, cwd=project)
    if result.returncode: fail(f"Gradle derlemesi başarısız oldu (kod {result.returncode}). İlk gerçek Gradle hatasını incele.", result.returncode)
    apks = list(project.glob("**/build/outputs/apk/debug/*.apk"))
    if not apks: fail("Gradle başarılı döndü ancak debug APK çıktısı bulunamadı.")
    OUT.mkdir(exist_ok=True)
    dest = OUT / "orbit-app-debug.apk"
    shutil.copy2(apks[0], dest)
    print(f"APK hazır: {dest}\nBoyut: {dest.stat().st_size:,} bayt")

if __name__ == "__main__": main()
