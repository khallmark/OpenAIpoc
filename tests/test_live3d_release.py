"""Release checks without a configured build, graphics stack or game CD."""
import ctypes
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def launcher():
    spec = importlib.util.spec_from_file_location("play", ROOT / "tools/play_live3d.py")
    play = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(play)
    return play


class Release(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source/data"
        self.dst = self.root / "OpenApoc.app/Contents/Resources/data"

    def copy(self, *options):
        subprocess.run(["cmake", f"-DSRC={self.src}", f"-DDST={self.dst}",
                        f"-DLOCK={self.root}/lock", *options, "-P",
                        ROOT / "cmake/apple/copy_bundle_data.cmake"], check=True)

    def test_public_data_only(self):
        for name in ("bulletsprites/city/00.png", "mods/live3d/models.dat",
                     "mods/live3d/battle/01.bin", "mods/base/base_gamestate",
                     "test_images/ufodata_titles.png", "ui/extra.png", "cd.iso"):
            file = self.src / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(b"private marker")
        (self.src / "ui/logo.png").write_bytes(b"public")
        (self.src / "placeholder.png").symlink_to(self.src / "cd.iso")
        self.dst.mkdir(parents=True)
        (self.dst / "old.png").write_bytes(b"private marker")
        self.copy()
        self.assertEqual([p.relative_to(self.dst).as_posix() for p in self.dst.rglob("*")
                          if p.is_file()], ["ui/logo.png"])

    def test_extractor_does_not_replace_signed_data(self):
        self.src.mkdir(parents=True)
        self.dst.mkdir(parents=True)
        signed = self.dst / "signed"
        signed.touch()
        (self.root / "lock.app-managed").touch()
        self.copy()
        self.assertTrue(signed.exists())

    def test_local_build_keeps_the_extracted_game(self):
        base = self.src / "mods/base/base_gamestate"
        base.parent.mkdir(parents=True)
        base.write_bytes(b"first")
        (self.src / "cd.iso").touch()
        (self.src / "link.png").symlink_to(self.src / "cd.iso")
        self.copy("-DEXTRACTED=ON")
        self.assertEqual((self.dst / "mods/base/base_gamestate").read_bytes(), b"first")
        # The extractor may finish after the app. Its copy adds to the bundle.
        (self.root / "lock.app-managed").touch()
        module = self.dst / "mods/live3d/tiles.so"
        module.parent.mkdir()
        module.touch()
        base.write_bytes(b"second")
        self.copy("-DEXTRACTED=ON")
        self.assertEqual((self.dst / "mods/base/base_gamestate").read_bytes(), b"second")
        self.assertTrue(module.exists())
        self.assertFalse((self.dst / "cd.iso").exists() or (self.dst / "link.png").exists())

    def test_bundle_kit(self):
        self.src = ROOT / "data"
        build = self.root / "build/mods/live3d"
        build.mkdir(parents=True)
        module = build / "tiles.so"
        module.write_bytes(b"module")
        (build / "models.dat").write_bytes(b"private marker")
        self.copy(f"-DMODULE={module}")
        self.assertEqual({p.name for p in (self.dst / "mods/live3d").iterdir()},
                         {"modinfo.xml", "tiles.so", "toronto.bin", "city-alien.bin"})
        tools = self.dst / "kit/tools"
        for name in ("play_live3d", "bake_live3d", "bake_battle3d", "bake_battle_models"):
            self.assertTrue((tools / f"{name}.py").is_file())
        viewer = tools / "city-explorer"
        self.assertTrue((viewer / "models/glb/dimension-gate.glb").is_file())
        for js in viewer.rglob("*.*js"):
            for dep in re.findall(r"""from ['"](\.[^'"]+)['"]""", js.read_text()):
                self.assertTrue((js.parent / dep).is_file(), f"{js.name} needs {dep}")

    @unittest.skipUnless(os.environ.get("OPENAPOC_TEST_PREFIX"), "needs an installed Live 3D build")
    def test_real_install(self):
        prefix = Path(os.environ["OPENAPOC_TEST_PREFIX"]).resolve()
        contents = prefix / "OpenApoc.app/Contents"
        if contents.exists():
            data, binaries = contents / "Resources/data", contents / "MacOS"
        else:
            data, binaries = prefix / "share/OpenApoc", prefix / "bin"
        suffix = ".exe" if os.name == "nt" else ""
        for exe in ("OpenApoc", "OpenApoc_DataExtractor"):
            self.assertTrue((binaries / (exe + suffix)).is_file())
        self.assertFalse((data / "bulletsprites").exists())
        self.assertFalse((data / "mods/base/base_gamestate").exists())
        mod = data / "mods/live3d"
        module, = mod.glob("tiles.*")
        self.assertEqual({p.name for p in mod.iterdir()},
                         {"modinfo.xml", module.name, "city-alien.bin", "toronto.bin"})
        if os.name == "nt":
            self.addCleanup(os.add_dll_directory(str(binaries)).close)
        self.assertTrue(ctypes.CDLL(str(module)).openapoc_tile_renderer_v3)

    def test_default_module(self):
        ui = (ROOT / "game/ui/CMakeLists.txt").read_text()
        self.assertNotIn("OpenApoc_Live3d MODULE EXCLUDE_FROM_ALL", ui)
        self.assertIn("add_dependencies(${CMAKE_PROJECT_NAME} OpenApoc_Live3d)",
                      (ROOT / "CMakeLists.txt").read_text())

    def test_install(self):
        rules = (ROOT / "CMakeLists.txt").read_text()
        self.assertNotIn("${CMAKE_SOURCE_DIR}data/", rules)
        self.assertIn("BUNDLE DESTINATION", rules)
        self.assertIn("share/OpenApoc", rules)

    def test_desktop_install_rules(self):
        # Exercise the real install(FILES) selections in script mode, without configuring.
        self.src.mkdir(parents=True)
        (self.src / "placeholder.png").write_bytes(b"public")
        (self.src / "marker.png").write_bytes(b"private marker")
        script = self.root / "install.cmake"
        script.write_text("""
cmake_minimum_required(VERSION 3.30)
function(install type source dest location)
    file(COPY "${source}" DESTINATION "${prefix}/${location}")
endfunction()
include("${repo}/cmake/public_data.cmake")
public_data("${src}")
live3d_data("${repo}")
""")
        subprocess.run(["cmake", f"-Drepo={ROOT}", f"-Dsrc={self.src}",
                        f"-Dprefix={self.root}/stage", "-P", script], check=True)
        data = self.root / "stage/share/OpenApoc"
        self.assertTrue((data / "placeholder.png").is_file())
        self.assertFalse((data / "marker.png").exists())
        self.assertTrue((data / "mods/live3d/modinfo.xml").is_file())
        self.assertTrue((data / "kit/tools/bake_battle_models.py").is_file())

    def test_installed_launch(self):
        play = launcher()
        data = self.dst
        mod = data / "mods/live3d"
        mod.mkdir(parents=True)
        iso = self.root / "my game.iso"
        iso.touch()
        home = self.root / "private"
        tools = data / "kit/tools"
        tools.mkdir(parents=True)
        (tools / "bake_live3d.py").touch()
        models = tools / "city-explorer/models"
        (models / "glb").mkdir(parents=True)
        for name in ("curtain.glb", "effects.glb"):
            (models / name).touch()
        calls = []

        def run(args, **kwargs):
            calls.append([str(arg) for arg in args])
            if "DataExtractor" in str(args[0]):
                base = Path(kwargs["cwd"]) / "data/mods/base"
                base.mkdir(parents=True, exist_ok=True)
                (base / "modinfo.xml").touch()
                (base / "base_gamestate").touch()
            elif args[0] == "uv":
                out = Path(args[-1])
                if out.name == "battle":
                    out.mkdir(parents=True, exist_ok=True)
                    (out / "props.dat").touch()
                    (out / "01.bin").touch()
                else:
                    out.write_bytes(b"OAL3\n\n" + play.city_stamp(models / "glb"))

        with patch.object(subprocess, "run", run):
            play.launch(data, iso, home)
            self.assertIn("--Game.Mods=base", calls[-1])
            self.assertFalse(any(call[0] == "uv" for call in calls))
            (mod / "tiles.so").touch()
            play.launch(data, iso, home)
            self.assertEqual([Path(c[2]).name for c in calls if c[0] == "uv"],
                             ["bake_live3d.py", "bake_battle3d.py", "bake_battle_models.py"])
            self.assertIn("--Game.TileRenderer=live3d", calls[-1])
            self.assertIn("--Game.Mods=base:live3d", calls[-1])
            self.assertIn(f"--Framework.CD={iso}", calls[-1])
            self.assertFalse(list(data.rglob("*.dat")))
            self.assertEqual(Path(calls[-1][0]).parent, data.parents[1] / "MacOS")
            calls.clear()
            play.launch(data, iso, home)
            self.assertEqual(len(calls), 1)
            (models / "glb/craft.glb").write_bytes(b"new craft")
            play.launch(data, iso, home)
            self.assertEqual([Path(c[2]).name for c in calls if c[0] == "uv"],
                             ["bake_live3d.py", "bake_battle3d.py", "bake_battle_models.py"])
            # An update of the battle bakers alone also reaches the private packs.
            calls.clear()
            (tools / "bake_battle3d.py").write_text("new")
            play.launch(data, iso, home)
            self.assertEqual([Path(c[2]).name for c in calls if c[0] == "uv"],
                             ["bake_battle3d.py", "bake_battle_models.py"])
            calls.clear()
            play.launch(data, iso, home)
            self.assertEqual(len(calls), 1)

    def test_same_name_new_content(self):
        play = launcher()
        library = self.root / "models/glb"
        library.mkdir(parents=True)
        inputs = [library / "craft.glb", library / "dimension-gate.glb",
                  library.parent / "effects.glb", library.parent / "curtain.glb"]
        for file in inputs:
            file.write_bytes(b"A")
        pack = self.root / "models.dat"
        pack.write_bytes(b"OAL3\n\n")
        self.assertFalse(play.current(pack, play.city_stamp(library)))
        for file in inputs:
            stamp = play.city_stamp(library)
            pack.write_bytes(b"OAL3\n\n" + stamp)
            self.assertTrue(play.current(pack, stamp))
            file.write_bytes(b"B")
            self.assertFalse(play.current(pack, play.city_stamp(library)))


if __name__ == "__main__":
    unittest.main()
