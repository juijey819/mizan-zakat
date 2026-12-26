"""Extract only the dependency jars required by the pinned Java 8 Pellet runtime."""

from pathlib import Path
import tarfile, zipfile, hashlib, os, subprocess, urllib.request, shutil, io

root = Path(__file__).resolve().parents[1]
cache = root / "engine/build"
cache.mkdir(exist_ok=True)


def fetch(key, url, digest):
    path = Path(os.environ.get(key, cache / "archives" / url.split("/")[-1]))
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("Mengambil", path.name, flush=True)
        partial = path.with_suffix(".part")
        with urllib.request.urlopen(url, timeout=120) as src, partial.open("wb") as out:
            shutil.copyfileobj(src, out)
        if hashlib.sha256(partial.read_bytes()).hexdigest() != digest:
            raise RuntimeError("Unduhan gagal verifikasi")
        partial.replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise RuntimeError("Hash tidak cocok: " + str(path))
    return path


def extract():
    dist = fetch(
        "ZAKAT_PROTEGE_ARCHIVE",
        "https://github.com/protegeproject/protege-distribution/releases/download/v5.2.0/Protege-5.2.0-linux.tar.gz",
        "855dd3c26f360dab437430aaa0d1942fe8d4a53e65c83af1ee96f0f1c5dbe05b",
    )
    plug = fetch(
        "ZAKAT_PELLET_PLUGIN",
        "https://raw.githubusercontent.com/Complexible/pellet/master/protege/plugin/com.clarkparsia.protege.plugin.pellet.jar",
        "eece39453d69ee12c23bb463882dff72471869a7bcb6374f89d992b82d044f25",
    )
    with tarfile.open(dist) as archive:
        for entry in archive:
            if "/bundles/" in entry.name and entry.name.endswith(".jar"):
                (cache / Path(entry.name).name).write_bytes(archive.extractfile(entry).read())
    for path in (plug, cache / "owlapi-osgidistribution.jar"):
        with zipfile.ZipFile(path) as archive:
            for entry in archive.namelist():
                if entry.startswith("lib/") and entry.endswith(".jar"):
                    (cache / Path(entry).name).write_bytes(archive.read(entry))
    (cache / "runtime.ready").touch()


if not (cache / "runtime.ready").exists():
    extract()
java = subprocess.run(["java", "-version"], capture_output=True, text=True, check=True)
if '"1.8.' not in java.stderr:
    raise RuntimeError("Pilih JDK 8 pada PATH")
subprocess.run(
    [
        "javac",
        "-encoding",
        "UTF-8",
        "-cp",
        str(cache / "*"),
        "-d",
        str(cache),
        *[str(p) for p in (root / "engine").glob("*.java")],
    ],
    check=True,
)
