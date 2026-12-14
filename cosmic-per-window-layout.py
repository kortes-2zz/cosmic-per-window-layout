#!/usr/bin/env python3
import sys
import threading
from pathlib import Path
from selectors import DefaultSelector, EVENT_READ

sys.path.insert(0, str(Path.home() / ".local/lib"))

import evdev
from evdev import ecodes
from pywayland.client import Display
from cosmic_protocols.cosmic_toplevel_info_unstable_v1 import ZcosmicToplevelInfoV1

XKB_CONFIG = Path.home() / ".config/cosmic/com.system76.CosmicComp/v1/xkb_config"

current_layout = "us"
active_window_id = None
window_layouts = {}
lock = threading.Lock()

def apply_layout(lang):
    global current_layout
    if lang == current_layout and XKB_CONFIG.exists():
        if f'layout: "{lang},' in XKB_CONFIG.read_text():
            return
    current_layout = lang
    order = "us,ru" if lang == "us" else "ru,us"
    config_text = f'''(
    rules: "",
    model: "",
    layout: "{order}",
    variant: ",",
    options: None,
    repeat_delay: 600,
    repeat_rate: 25,
)
'''
    XKB_CONFIG.write_text(config_text)

def toggle_current_window_layout():
    with lock:
        new_lang = "ru" if current_layout == "us" else "us"
        apply_layout(new_lang)
        if active_window_id is not None:
            window_layouts[active_window_id] = new_lang

def watch_keyboard():
    devices = []
    for path in evdev.list_devices():
        try:
            dev = evdev.InputDevice(path)
            keys = dev.capabilities().get(ecodes.EV_KEY, [])
            if ecodes.KEY_LEFTCTRL in keys and ecodes.KEY_LEFTSHIFT in keys:
                devices.append(dev)
        except Exception:
            pass

    sel = DefaultSelector()
    for dev in devices:
        sel.register(dev, EVENT_READ)

    pressed = set()
    combo_triggered = False

    while True:
        for key, _ in sel.select():
            try:
                for event in key.fileobj.read():
                    if event.type == ecodes.EV_KEY:
                        if event.value == 1:
                            pressed.add(event.code)
                            ctrl = (ecodes.KEY_LEFTCTRL in pressed or ecodes.KEY_RIGHTCTRL in pressed)
                            shift = (ecodes.KEY_LEFTSHIFT in pressed or ecodes.KEY_RIGHTSHIFT in pressed)
                            if ctrl and shift and len(pressed) == 2 and not combo_triggered:
                                combo_triggered = True
                                toggle_current_window_layout()
                            elif len(pressed) > 2:
                                combo_triggered = True
                        elif event.value == 0:
                            pressed.discard(event.code)
                            if not pressed:
                                combo_triggered = False
            except Exception:
                pass

def on_toplevel(info, toplevel):
    win_id = id(toplevel)

    def on_state(tl, state_bytes):
        global active_window_id
        states = [int.from_bytes(state_bytes[i:i+4], "little") for i in range(0, len(state_bytes), 4)]
        if 2 in states:
            with lock:
                if active_window_id != win_id:
                    active_window_id = win_id
                    saved = window_layouts.get(win_id, "us")
                    apply_layout(saved)

    def on_closed(tl):
        window_layouts.pop(win_id, None)
        tl.destroy()

    toplevel.dispatcher["state"] = on_state
    toplevel.dispatcher["closed"] = on_closed

if __name__ == "__main__":
    apply_layout("us")
    threading.Thread(target=watch_keyboard, daemon=True).start()

    display = Display()
    display.connect()
    registry = display.get_registry()

    def on_global(reg, name, interface, version):
        if interface == "zcosmic_toplevel_info_v1":
            info = reg.bind(name, ZcosmicToplevelInfoV1, min(version, 1))
            info.dispatcher["toplevel"] = on_toplevel

    registry.dispatcher["global"] = on_global
    display.roundtrip()

    while True:
        display.dispatch(block=True)
