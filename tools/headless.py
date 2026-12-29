"""Run the PPSSPP libretro core with software video and discarded audio."""
import argparse
import ctypes as c
import time
import os
from pathlib import Path
from PIL import Image
from archive import WORK

ROOT = WORK / "emulator/headless"
BUTTONS = "cross square select start up down left right circle triangle l r".split()
OPTIONS = {
    b"ppsspp_software_rendering": b"enabled",
    b"ppsspp_internal_resolution": b"480x272",
    b"ppsspp_frameskip": b"0",
    b"ppsspp_cropto16x9": b"disabled",
    b"ppsspp_memstick_inserted": b"enabled",
}


class Game(c.Structure):
    _fields_ = [("path", c.c_char_p), ("data", c.c_void_p), ("size", c.c_size_t),
                ("meta", c.c_char_p)]


class Variable(c.Structure):
    _fields_ = [("key", c.c_char_p), ("value", c.c_char_p)]


class Core:
    def __init__(self, path):
        self.dll = c.CDLL(str(ROOT / "ppsspp_libretro.dll"))
        self.callbacks = []
        self.buttons = set()
        self.frame = None
        self.pixel = 1
        self.dirs = {9: str(Path(os.getenv("GBR_SYSTEM", ROOT / "system")).resolve()).encode(),
                     31: str(Path(os.getenv("GBR_PROFILE", ROOT / "save")).resolve()).encode()}
        for folder in self.dirs.values():
            Path(folder.decode()).mkdir(parents=True, exist_ok=True)
        self.register("environment", c.c_bool, (c.c_uint, c.c_void_p), self.environment)
        self.register("video_refresh", None, (c.c_void_p, c.c_uint, c.c_uint, c.c_size_t), self.video)
        self.register("audio_sample", None, (c.c_int16, c.c_int16), lambda a,b: None)
        self.register("audio_sample_batch", c.c_size_t, (c.c_void_p, c.c_size_t), lambda data,n: n)
        self.register("input_poll", None, (), lambda: None)
        self.register("input_state", c.c_int16, (c.c_uint,)*4, self.input)
        self.dll.retro_init()
        self.game = Game(str(path.resolve()).encode(), None, 0, None)
        if not self.dll.retro_load_game(c.byref(self.game)):
            raise RuntimeError("Core rejected image")
        self.dll.retro_get_memory_data.restype = c.c_void_p
        self.dll.retro_get_memory_size.restype = c.c_size_t
        self.dll.retro_serialize_size.restype = c.c_size_t
        self.dll.retro_serialize.restype = c.c_bool
        self.dll.retro_unserialize.restype = c.c_bool

    def state(self, name, save):
        states = WORK / "emulator/states"
        states.mkdir(exist_ok=True)
        path = states / (name + ".state")
        if save:
            data = c.create_string_buffer(self.dll.retro_serialize_size())
            if not self.dll.retro_serialize(data, len(data)):
                raise RuntimeError("Save failed")
            path.write_bytes(data.raw)
        else:
            data = path.read_bytes()
            if not self.dll.retro_unserialize(data, len(data)):
                raise RuntimeError("Load failed")

    def register(self, name, result, params, method):
        cb = c.CFUNCTYPE(result, *params)(method)
        self.callbacks.append(cb)
        getattr(self.dll, "retro_set_"+name)(cb)

    def environment(self, cmd, data):
        if not data:
            return cmd == 65587
        if cmd in self.dirs:
            c.c_char_p.from_address(data).value = self.dirs[cmd]
            return True
        if cmd == 15:
            var = Variable.from_address(data)
            var.value = OPTIONS.get(var.key)
            return bool(var.value)
        if cmd == 10:
            self.pixel = c.c_uint.from_address(data).value
            return self.pixel == 1
        if cmd in (17, 47, 51):
            c.c_bool.from_address(data).value = False
            return True
        if cmd in (39, 52):
            c.c_uint.from_address(data).value = 0
            return True
        if cmd == 65583:
            c.c_uint.from_address(data).value = 3
            return True
        return cmd in (11, 16, 32, 35, 37, 53, 54, 55, 67, 68)

    def input(self, port, device, index, button):
        if port or device != 1:
            return 0
        if button == 256:
            return sum(1 << b for b in self.buttons)
        return int(button in self.buttons)

    def video(self, data, width, height, pitch):
        if data and width and height and data != c.c_void_p(-1).value:
            self.frame = (width, height, pitch, c.string_at(data, pitch*height))

    def run(self, count):
        for _ in range(count):
            self.dll.retro_run()
            if not self.frame or not any(self.frame[3][0:1000:8]):
                time.sleep(0.002)

    def logo(self):
        for attempt in range(300):
            self.run(30)
            if self.frame and sum(self.frame[3][:1000:8]) > 20000:
                return
        raise RuntimeError("Startup logo not reached")

    def campaign(self):
        # The asynchronous boot time varies. Identify the menu by its white
        # frame and cyan help bar, then let its animation settle.
        for attempt in range(160):
            self.run(60)
            if self.frame:
                width, height, pitch, pixels = self.frame
                if width == 480 and height in (270, 272):
                    edge = (5 + (height-270)//2)*pitch + 8*4
                    bar = (232 + (height-270)//2)*pitch + 8*4
                    if pixels[edge:edge+3] == b"\xff"*3 and pixels[bar:bar+3] == bytes([165,123,0]):
                        self.run(60)
                        return
            if attempt >= 12 and attempt % 3 == 0:
                self.buttons.add(BUTTONS.index("start"))
                self.run(8)
                self.buttons.clear()
        raise RuntimeError("Campaign menu not reached")

    def shot(self, name):
        if not self.frame:
            raise RuntimeError("No software frame")
        width, height, pitch, pixels = self.frame
        out = WORK / "ui" / (name+".png")
        Image.frombytes("RGB", (width,height), pixels, "raw", "BGRX", pitch, 1).save(out)
        print(out, flush=True)

    def close(self):
        self.dll.retro_unload_game()
        self.dll.retro_deinit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    parser.add_argument("steps", nargs="+")
    args = parser.parse_args()
    core = Core(args.image)
    try:
        for step in args.steps:
            if step.isnumeric():
                core.run(int(step))
            elif step == "logo":
                core.logo()
            elif step == "campaign":
                core.campaign()
            elif step.split(":")[0].split("+")[0] in BUTTONS:
                keys, _, duration = step.partition(":")
                core.buttons.update(BUTTONS.index(key) for key in keys.split("+"))
                core.run(int(duration or 8))
                core.buttons.clear()
                core.run(8)
            elif step.startswith("shot="):
                core.shot(step[5:])
            elif step.startswith(("save=", "load=")):
                core.state(step[5:], step.startswith("save="))
            else:
                raise ValueError(step)
    finally:
        core.close()
