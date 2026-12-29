"""
Scooby-Doo! and the Spooky Swamp (PC, 2010) — Native Mod Menu & Hidden Worlds Launcher

Patches built-in Torus Engine gameplay flags, static physics/character values,
and unused developer world descriptors directly inside EntityTemplate
(HNK 0xefc695cd, 24-byte property format) in pc/Packfile.dat in <0.1 seconds.

Requirements: Python 3.10+ (standard library only, no external packages).

Usage:
  Interactive menu : python mod_menu.py
  Show status      : python mod_menu.py --status
  Apply via CLI    : python mod_menu.py --enable god_mode super_speed --level DOJO
  Reset to vanilla : python mod_menu.py --reset
  Custom path      : python mod_menu.py --packfile "C:/path/to/pc/Packfile.dat"
"""

from __future__ import annotations

import argparse
import struct
import sys
import zlib
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_HASH = 0xEFC695CD
CHUNK_ENTITY_TEMPLATE = 0x41008
PROP_STRIDE = 24  # Spooky Swamp uses 24-byte property entries (w0..w5)

HIDDEN_LEVELS = [
    ("DOJO", "Training room + hidden Fight Club lever + all SCOOBY letters & sandwich pickups"),
    ("Materials", "Physics & surface material test gallery (Cloth/Metal/Slippery) + teleporters"),
    ("Puzzle", "Large 10-room color-coded puzzle hub (Red/Blue/Green/Yellow + Puzzle_GuessWho)"),
]


def f32(val: float) -> int:
    return struct.unpack("<I", struct.pack("<f", val))[0]


def align_up(val: int, align: int) -> int:
    return (val + align - 1) & ~(align - 1)


def resolve_packfile(cli_path: Path | None) -> Path:
    if cli_path is not None:
        if not cli_path.exists():
            raise FileNotFoundError(f"Packfile not found: {cli_path}")
        return cli_path.resolve()

    candidates = [
        Path.cwd() / "pc" / "Packfile.dat",
        SCRIPT_DIR / "pc" / "Packfile.dat",
        SCRIPT_DIR.parent / "pc" / "Packfile.dat",
    ]
    for cand in candidates:
        if cand.exists():
            return cand.resolve()

    raise FileNotFoundError(
        "Could not find pc/Packfile.dat.\n"
        "Place mod_menu.py and mod_menu.bat inside your Scooby-Doo! and the Spooky Swamp folder "
        "(next to Scooby2.exe), or pass --packfile <path/to/pc/Packfile.dat>."
    )


MODS: list[dict] = [
    {
        "id": "god_mode",
        "name": "God Mode (Immunity + instant courage regen + no fall damage + 0 snack loss)",
        "patches": {
            ("EntityStaticCharacterGlobals", "m_uRefillCourageAddAmount"): 9999,
            ("EntityStaticCharacterGlobals", "m_fRefillCourageUpdateTime"): f32(0.05),
            ("EntityStaticCharacterGlobals", "m_fTimeAfterHitToRefillCourage"): f32(0.0),
            ("EntityStaticCharacterGlobals", "m_uCourageLossFromRespawn"): 0,
            ("EntityStaticCharacterGlobals", "m_fPercentageOfSnacksToLoseWhenPlayerDies"): f32(0.0),
            ("EntityStaticDebug", "m_bDisableFallDamage"): 1,
            ("EntityRespawnPlayer", "m_bDisablePlayerHealthLoss"): 1,
        },
        "check": ("EntityStaticCharacterGlobals", "m_uRefillCourageAddAmount", 9999),
    },
    {
        "id": "snack_magnet",
        "name": "Snack Magnet (huge pickup pull radius and faster drag-in)",
        "patches": {
            ("EntityStaticPickUpConstants", "m_afpStationaryRadius[0]"): f32(10.0),
            ("EntityStaticPickUpConstants", "m_afpStationaryRadius[1]"): f32(12.0),
            ("EntityPickUpManagerScooby", "m_fpPickUpDragInSpeed"): f32(0.8),
        },
        "check": ("EntityStaticPickUpConstants", "m_afpStationaryRadius[1]", f32(12.0)),
    },
    {
        "id": "cheat_menu",
        "name": "Hidden Dev Cheat Menu (level/objective select + unlock test levels)",
        "patches": {
            ("EntityLevelScooby", "m_bShowCheatMenuSelectRegion"): 1,
            ("EntityStaticDebug", "m_bDebugGoToCheatMenuOnQuit"): 1,
            ("EntityStaticDebug", "m_bDebugLoadObjectivesFromCheatMenu"): 1,
        },
        "special": "unlock_test_levels",
        "check": ("EntityStaticDebug", "m_bDebugGoToCheatMenuOnQuit", 1),
    },
    {
        "id": "unlock_cases",
        "name": "Unlock All Case Files (m_bDebugUnlockCaseFiles)",
        "patches": {
            ("EntityStaticDebug", "m_bDebugUnlockCaseFiles"): 1,
        },
        "check": ("EntityStaticDebug", "m_bDebugUnlockCaseFiles", 1),
    },
    {
        "id": "auto_jigsaw",
        "name": "Auto-Complete Jigsaw Puzzles (m_bDebugJigsawPuzzleStartComplete)",
        "patches": {
            ("EntityStaticDebug", "m_bDebugJigsawPuzzleStartComplete"): 1,
        },
        "check": ("EntityStaticDebug", "m_bDebugJigsawPuzzleStartComplete", 1),
    },
    {
        "id": "super_jump",
        "name": "Super Jump (2x jump height)",
        "patches": {
            ("EntityStaticCharacter", "m_fJumpHeight"): f32(4.2),
        },
        "special": "character_jump_overrides",
        "check": ("EntityStaticCharacter", "m_fJumpHeight", f32(4.2)),
    },
    {
        "id": "super_speed",
        "name": "Super Speed (2x running, root-motion animation, and air speed)",
        "patches": {
            ("EntityStaticCharacter", "m_fRunAnimSpeedMultiplier"): f32(2.8),
            ("EntityStaticCharacter", "m_fRunAnimSpeedAlertMultiplier"): f32(2.5),
            ("EntityStaticCharacter", "m_fWalkAnimSpeedMultiplier"): f32(2.0),
            ("EntityStaticCharacter", "m_fWalkAnimSpeedAlertMultiplier"): f32(2.2),
            ("EntityStaticCharacter", "m_fAcceleration"): f32(160.0),
            ("EntityStaticCharacterGlobals", "m_fRunAnimationMaxRate"): f32(2.0),
            ("EntityStaticCharacterGlobals", "m_fRunAnimationMinRate"): f32(0.8),
            ("EntityStaticCharacterGlobals", "m_fWalkAnimationMaxRate"): f32(3.0),
            ("EntityStaticCharacterGlobals", "m_fPhysicsDrivenMovementSpeed"): f32(6.8),
            ("EntityStaticCharacterGlobals", "m_fInAirMovementSpeed"): f32(7.5),
        },
        "special": "character_speed_overrides",
        "check": ("EntityStaticCharacter", "m_fRunAnimSpeedMultiplier", f32(2.8)),
    },
    {
        "id": "moon_gravity",
        "name": "Moon Gravity (global gravity -11 instead of -30 + extended float)",
        "patches": {
            ("EntityStaticCharacterGlobals", "m_fFloatJumpMaxTime"): f32(2.0),
            ("EntityStaticCharacterGlobals", "m_fFloatJumpFallSpeed"): f32(1.5),
            ("EntityStaticCharacterGlobals", "m_fSlamGravityMultiplier"): f32(1.8),
        },
        "special": "moon_gravity",
        "check": ("EntityStaticCharacterGlobals", "m_fFloatJumpMaxTime", f32(2.0)),
    },
    {
        "id": "hide_hud",
        "name": "Photo Mode — Hide HUD (m_bDebugDisableHUD)",
        "patches": {
            ("EntityStaticDebug", "m_bDebugDisableHUD"): 1,
        },
        "check": ("EntityStaticDebug", "m_bDebugDisableHUD", 1),
    },
    {
        "id": "show_coords",
        "name": "Show XYZ Coordinates + FPS Graph + RAM Overlay",
        "patches": {
            ("EntityStaticDebug", "m_bDebugDisplayCoordinates"): 1,
            ("EntityStaticDebug", "m_bDebugRenderFrameRateWormGraph"): 1,
            ("EntityStaticDebug", "m_bDebugRenderRAMUsage"): 1,
        },
        "check": ("EntityStaticDebug", "m_bDebugDisplayCoordinates", 1),
    },
    {
        "id": "skip_cutscenes",
        "name": "Skip Cutscenes & Pop-up ShoutOut Screens",
        "patches": {
            ("EntityStaticDebug", "m_bDebugDisableCutScenes"): 1,
            ("EntityStaticDebug", "m_bDebugDisableShoutOutScreens"): 1,
        },
        "check": ("EntityStaticDebug", "m_bDebugDisableCutScenes", 1),
    },
    {
        "id": "dev_visuals",
        "name": "Dev Debug Visuals (collision spheres, area triggers, AI states)",
        "patches": {
            ("EntityStaticDebug", "m_bDebugRenderCollisionSpheres"): 1,
            ("EntityStaticDebug", "m_bDebugRenderAreaTriggers"): 1,
            ("EntityStaticDebug", "m_bDebugRenderActorStates"): 1,
        },
        "check": ("EntityStaticDebug", "m_bDebugRenderCollisionSpheres", 1),
    },
    {
        "id": "plague_mode",
        "name": "Plague Mode (bumping into characters/enemies launches them like bowling pins)",
        "patches": {
            ("EntityStaticDebug", "m_bPlagueMode"): 1,
        },
        "check": ("EntityStaticDebug", "m_bPlagueMode", 1),
    },
]


def read_template_hnk_from_pak(pak_path: Path) -> bytes:
    with open(pak_path, "rb") as f:
        magic, count = struct.unpack("<4sI", f.read(8))
        if magic != b"PAK\x00":
            raise ValueError(f"Unexpected Packfile magic: {magic!r}")
        for _ in range(count):
            h, off, sz = struct.unpack("<III", f.read(12))
            if h == TEMPLATE_HASH:
                f.seek(off)
                raw = f.read(sz)
                if raw[:4] != b"!ZLS":
                    raise ValueError("EntityTemplate entry is not !ZLS compressed")
                return zlib.decompress(raw[8:])
    raise KeyError(f"EntityTemplate ({TEMPLATE_HASH:#010x}) not found in {pak_path}")


def backup_path_for(pak_path: Path) -> Path:
    return pak_path.parent / "EntityTemplate_original.hnk"


def ensure_original_backup(pak_path: Path) -> bytes:
    bpath = backup_path_for(pak_path)
    if bpath.exists():
        return bpath.read_bytes()
    data = read_template_hnk_from_pak(pak_path)
    bpath.write_bytes(data)
    return data


def find_chunk_offset(hnk: bytes, target_type: int) -> tuple[int, int]:
    pos = 0
    while pos + 8 <= len(hnk):
        csz, ctyp = struct.unpack_from("<II", hnk, pos)
        if ctyp == target_type:
            return pos + 8, csz
        pos += 8 + csz
    raise KeyError(f"Chunk {target_type:#x} not found in HNK")


class TemplateLayout24:
    """Parsed layout of Spooky Swamp 24-byte-stride 0x41008 EntityTemplate."""

    def __init__(self, hnk: bytes) -> None:
        self.pay_off, self.pay_sz = find_chunk_offset(hnk, CHUNK_ENTITY_TEMPLATE)
        pay = hnk[self.pay_off : self.pay_off + self.pay_sz]
        self.hdr = struct.unpack_from("<20I", pay, 0)
        n_cls, cls_tbl, cls_str, name_ptrs, prop_str = self.hdr[0], self.hdr[1], self.hdr[2], self.hdr[4], self.hdr[8]
        self.prop_str = prop_str
        self.inst_str = self.hdr[18]
        self.inst_sec = self.hdr[17]
        self.vec4_pool = self.hdr[15]

        def cstr_at(base: int, rel: int) -> str:
            off = base + rel
            if off >= len(pay):
                return ""
            return pay[off : off + 128].split(b"\x00", 1)[0].decode("latin1", errors="replace")

        self.cstr_at = cstr_at
        self.cls_names = [
            cstr_at(cls_str, struct.unpack_from("<I", pay, name_ptrs + i * 4)[0])
            for i in range(n_cls)
        ]

        self.prop_offsets: dict[tuple[str, str], int] = {}
        for ci in range(n_cls):
            rec = struct.unpack_from("<8I", pay, cls_tbl + ci * 32)
            pblock = rec[1]
            if pblock == 0 or pblock + 8 > len(pay):
                continue
            n_props, p_off = struct.unpack_from("<II", pay, pblock)
            if n_props == 0 or p_off == 0 or p_off + n_props * PROP_STRIDE > len(pay):
                continue
            cname = self.cls_names[ci]
            for pi in range(n_props):
                entry_off = p_off + pi * PROP_STRIDE
                w0 = struct.unpack_from("<I", pay, entry_off)[0]
                pname = cstr_at(prop_str, w0)
                self.prop_offsets[(cname, pname)] = self.pay_off + entry_off + 8

        grav_rel = struct.unpack_from("<I", hnk, self.prop_offsets[("EntityStaticPhysicsConstants", "m_v4Gravity")])[0]
        self.gravity_y_off = self.pay_off + self.vec4_pool + grav_rel + 4

        self.level_instances = self._scan_instances(pay, self.cls_names.index("EntityStaticLevelDescriptor"))
        self.char_instances = self._scan_instances(pay, self.cls_names.index("EntityStaticCharacter"))

    def _scan_instances(self, pay: bytes, target_cls: int) -> list[dict[str, tuple[int, int, int]]]:
        found = []
        off = self.inst_sec
        while off + 8 + PROP_STRIDE <= len(pay):
            cnt, ptr = struct.unpack_from("<II", pay, off)
            if 1 <= cnt <= 200 and ptr == off + 8 and ptr + cnt * PROP_STRIDE <= len(pay):
                ok = True
                pmap: dict[str, tuple[int, int, int]] = {}
                for k in range(cnt):
                    eoff = ptr + k * PROP_STRIDE
                    w0, w1, w2, _w3, w4, _w5 = struct.unpack_from("<6I", pay, eoff)
                    if w4 != target_cls or w0 >= self.hdr[9]:
                        ok = False
                        break
                    pn = self.cstr_at(self.prop_str, w0)
                    pmap[pn] = (w1, w2, self.pay_off + eoff + 8)
                if ok:
                    found.append(pmap)
                    off = ptr + cnt * PROP_STRIDE
                    continue
            off += 4
        return found

    def level_by_name(self, hnk: bytes, name: str) -> dict[str, tuple[int, int, int]] | None:
        pay = hnk[self.pay_off : self.pay_off + self.pay_sz]
        for inst in self.level_instances:
            if "m_szName" in inst:
                cur_rel = struct.unpack_from("<I", hnk, inst["m_szName"][2])[0]
                s = pay[self.inst_str + cur_rel : self.inst_str + cur_rel + 64].split(b"\x00", 1)[0].decode("latin1", errors="replace")
                if s == name:
                    return inst
        return None


def get_active_state(hnk: bytes, orig_hnk: bytes) -> tuple[set[str], str | None]:
    layout = TemplateLayout24(orig_hnk)
    enabled: set[str] = set()
    for mod in MODS:
        cname, pname, expected_w2 = mod["check"]
        off = layout.prop_offsets.get((cname, pname))
        if off is not None and struct.unpack_from("<I", hnk, off)[0] == expected_w2:
            enabled.add(mod["id"])

    active_warp: str | None = None
    swamp = layout.level_by_name(orig_hnk, "Swamp")
    if swamp is not None and "m_szHunkName" in swamp:
        cur_hunk_rel = struct.unpack_from("<I", hnk, swamp["m_szHunkName"][2])[0]
        pay = hnk[layout.pay_off : layout.pay_off + layout.pay_sz]
        cur_hunk = pay[layout.inst_str + cur_hunk_rel : layout.inst_str + cur_hunk_rel + 64].split(b"\x00", 1)[0].decode("latin1", errors="replace")
        for lname, _desc in HIDDEN_LEVELS:
            tgt = layout.level_by_name(orig_hnk, lname)
            if tgt and "m_szHunkName" in tgt:
                t_rel = tgt["m_szHunkName"][1]
                t_hunk = pay[layout.inst_str + t_rel : layout.inst_str + t_rel + 64].split(b"\x00", 1)[0].decode("latin1", errors="replace")
                if cur_hunk == t_hunk:
                    active_warp = lname
                    break

    return enabled, active_warp


def write_template_hnk_to_pak(pak_path: Path, new_hnk: bytes) -> None:
    comp = zlib.compress(new_hnk, level=9)
    new_raw = b"!ZLS" + struct.pack("<I", len(new_hnk)) + comp

    try:
        with open(pak_path, "r+b") as f:
            magic, count = struct.unpack("<4sI", f.read(8))
            if magic != b"PAK\x00":
                raise ValueError(f"Unexpected Packfile magic: {magic!r}")

            table_pos = None
            old_off = old_sz = 0
            for i in range(count):
                pos = 8 + i * 12
                h, off, sz = struct.unpack("<III", f.read(12))
                if h == TEMPLATE_HASH:
                    table_pos = pos
                    old_off, old_sz = off, sz
                    break

            if table_pos is None:
                raise KeyError("EntityTemplate entry not found in Packfile.dat")

            f.seek(0, 2)
            fsize = f.tell()

            if len(new_raw) <= old_sz:
                new_off = old_off
                f.seek(new_off)
                f.write(new_raw)
                if len(new_raw) < old_sz:
                    f.write(b"\x00" * (old_sz - len(new_raw)))
            elif old_off + old_sz == fsize:
                new_off = old_off
                f.seek(new_off)
                f.write(new_raw)
                f.truncate()
            else:
                new_off = align_up(fsize, 0x40)
                if new_off + len(new_raw) >= 2 * 1024**3:
                    raise RuntimeError("Packfile.dat would exceed the 2 GB 32-bit offset limit")
                f.seek(fsize)
                if new_off > fsize:
                    f.write(b"\x00" * (new_off - fsize))
                f.write(new_raw)

            f.seek(table_pos)
            f.write(struct.pack("<III", TEMPLATE_HASH, new_off, len(new_raw)))
            f.flush()
    except PermissionError as e:
        raise RuntimeError("Cannot write Packfile.dat — close the game (Scooby2.exe) first!") from e


def build_patched_hnk(orig_hnk: bytes, selected_ids: set[str], warp_level: str | None) -> bytearray:
    buf = bytearray(orig_hnk)
    layout = TemplateLayout24(orig_hnk)

    for mod in MODS:
        if mod["id"] not in selected_ids:
            continue
        for (cname, pname), new_w2 in mod["patches"].items():
            off = layout.prop_offsets.get((cname, pname))
            if off is None:
                raise KeyError(f"Missing property {cname}.{pname} in EntityTemplate")
            struct.pack_into("<I", buf, off, new_w2)

        spec = mod.get("special")
        if spec == "moon_gravity":
            struct.pack_into("<f", buf, layout.gravity_y_off, -11.0)
        elif spec == "character_speed_overrides":
            for cinst in layout.char_instances:
                for pkey in ("m_fRunAnimSpeedMultiplier", "m_fRunAnimSpeedAlertMultiplier"):
                    if pkey in cinst:
                        _t, orig_w2, w2_off = cinst[pkey]
                        orig_f = struct.unpack("<f", struct.pack("<I", orig_w2))[0]
                        struct.pack_into("<f", buf, w2_off, max(2.4, orig_f * 2.0))
        elif spec == "character_jump_overrides":
            for cinst in layout.char_instances:
                if "m_fJumpHeight" in cinst:
                    _t, orig_w2, w2_off = cinst["m_fJumpHeight"]
                    orig_f = struct.unpack("<f", struct.pack("<I", orig_w2))[0]
                    struct.pack_into("<f", buf, w2_off, max(4.2, orig_f * 2.0))
        elif spec == "unlock_test_levels":
            for linst in layout.level_instances:
                if "m_bTestLevelOnly" in linst:
                    _t, _v, w2_off = linst["m_bTestLevelOnly"]
                    struct.pack_into("<I", buf, w2_off, 0)

    if warp_level is not None:
        target = layout.level_by_name(orig_hnk, warp_level)
        swamp = layout.level_by_name(orig_hnk, "Swamp")
        if target is None or swamp is None:
            raise KeyError(f"Level descriptor '{warp_level}' not found")
        # Redirect Swamp (loaded on New Game / Continue) while keeping m_szName="Swamp" & m_uHashName intact
        for field in ("m_szHunkName", "m_szPlacementSetName", "m_szLevelScript"):
            if field in target and field in swamp:
                _t, src_val, _off = target[field]
                struct.pack_into("<I", buf, swamp[field][2], src_val)
        # Ensure screen never stays black (ELEVELFADEMODE_NONE + m_bDebugDisableFadePoly)
        if "m_uLevelStartFadeMode" in swamp:
            struct.pack_into("<I", buf, swamp["m_uLevelStartFadeMode"][2], 0x290000)
        struct.pack_into("<I", buf, layout.prop_offsets[("EntityStaticDebug", "m_bDebugDisableFadePoly")], 1)

    return buf


def apply_mods(pak_path: Path, selected_ids: set[str], warp_level: str | None) -> None:
    orig_hnk = ensure_original_backup(pak_path)
    new_hnk = build_patched_hnk(orig_hnk, selected_ids, warp_level)
    write_template_hnk_to_pak(pak_path, bytes(new_hnk))
    parts = []
    if selected_ids:
        parts.append(f"mods ({len(selected_ids)}): {', '.join(sorted(selected_ids))}")
    if warp_level:
        parts.append(f"HIDDEN WORLD (load Swamp / Continue / New Game): {warp_level}")
    if parts:
        print(f"Applied to {pak_path.name} -> " + " | ".join(parts))
    else:
        print(f"Restored clean vanilla EntityTemplate in {pak_path.name}!")


def print_menu(selected: set[str], warp_level: str | None) -> None:
    print("\n============================================================================")
    print("  Scooby-Doo! and the Spooky Swamp (PC) — Native Mod Menu & Hidden Worlds")
    print("============================================================================")
    for idx, mod in enumerate(MODS, 1):
        flag = "[ON] " if mod["id"] in selected else "[off]"
        print(f"  {idx:2d}. {flag} {mod['name']}")
    print("----------------------------------------------------------------------------")
    print("  HIDDEN DEVELOPER WORLDS (launch game -> Continue / New Game [Swamp]):")
    norm_mark = " <-- ACTIVE" if warp_level is None else ""
    print(f"  L0. Normal Swamp (vanilla){norm_mark}")
    for i, (lname, desc) in enumerate(HIDDEN_LEVELS, 1):
        mark = " <-- ACTIVE" if warp_level == lname else ""
        print(f"  L{i}. {lname:11s} - {desc}{mark}")
    print("----------------------------------------------------------------------------")
    print("  Type numbers/codes to toggle (e.g. '1 7 L1')")
    print("  [A] Apply & save to Packfile.dat  |  [R] Reset to vanilla  |  [0] Exit")
    print("============================================================================")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scooby-Doo! and the Spooky Swamp (PC) Native Mod Menu")
    parser.add_argument("--packfile", type=Path, default=None, help="Path to pc/Packfile.dat")
    parser.add_argument("--status", action="store_true", help="Show currently active mods in Packfile.dat")
    parser.add_argument("--reset", action="store_true", help="Reset all mods and level warp back to vanilla")
    parser.add_argument("--enable", nargs="*", help="Enable exact list of mod IDs")
    parser.add_argument("--level", default=None, help="Redirect Swamp to a hidden developer world (or 'none')")
    args = parser.parse_args()

    pak_path = resolve_packfile(args.packfile)
    orig_hnk = ensure_original_backup(pak_path)
    cur_hnk = read_template_hnk_from_pak(pak_path)
    selected, warp_level = get_active_state(cur_hnk, orig_hnk)

    if args.status:
        print_menu(selected, warp_level)
        return

    if args.reset:
        apply_mods(pak_path, set(), None)
        return

    if args.enable is not None or args.level is not None:
        new_sel = selected if args.enable is None else set(args.enable)
        valid = {m["id"] for m in MODS}
        bad = [x for x in new_sel if x not in valid]
        if bad:
            raise ValueError(f"Unknown mod IDs: {bad}. Available: {sorted(valid)}")
        new_lvl = warp_level
        if args.level is not None:
            if args.level.lower() in ("none", "normal", "0", "off"):
                new_lvl = None
            else:
                lmap = {x[0].lower(): x[0] for x in HIDDEN_LEVELS}
                if args.level.lower() not in lmap:
                    raise ValueError(f"Unknown hidden world '{args.level}'. Available: {[x[0] for x in HIDDEN_LEVELS]}")
                new_lvl = lmap[args.level.lower()]
        apply_mods(pak_path, new_sel, new_lvl)
        return

    while True:
        print_menu(selected, warp_level)
        cmd = input("Choice > ").strip().lower()
        if not cmd or cmd in ("0", "q", "exit"):
            break
        if cmd == "r":
            selected.clear()
            warp_level = None
            apply_mods(pak_path, selected, warp_level)
            continue
        if cmd == "a":
            apply_mods(pak_path, selected, warp_level)
            continue
        tokens = cmd.replace(",", " ").split()
        changed = False
        for tok in tokens:
            if tok == "l0":
                warp_level = None
                changed = True
            elif tok.startswith("l") and tok[1:].isdigit():
                li = int(tok[1:]) - 1
                if 0 <= li < len(HIDDEN_LEVELS):
                    warp_level = HIDDEN_LEVELS[li][0]
                    changed = True
            elif tok.isdigit():
                i = int(tok) - 1
                if 0 <= i < len(MODS):
                    mid = MODS[i]["id"]
                    if mid in selected:
                        selected.remove(mid)
                    else:
                        selected.add(mid)
                    changed = True
        if not changed:
            print("Unknown command. Enter mod numbers (e.g. '1 7'), 'L1' (DOJO), 'A' to apply, 'R' to reset, or '0' to exit.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)
