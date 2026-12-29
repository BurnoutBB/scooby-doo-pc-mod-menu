# Scooby-Doo! PC Mod Menu & Hidden Developer Level Launcher

Native `EntityTemplate` mod menus and unused developer level launchers for the PC versions of both Torus Games Scooby-Doo titles:

* **Scooby-Doo! First Frights** (2009) — `first_frights/`
* **Scooby-Doo! and the Spooky Swamp** (2010) — `spooky_swamp/`

No DLL injection, no memory hacking, no external Python dependencies (Python 3.10+ standard library only). Patches apply directly to `EntityTemplate` (`0xefc695cd`) inside `pc/Packfile.dat` in under 0.1 seconds and automatically keep a clean backup (`pc/EntityTemplate_original.hnk`) so you can revert to vanilla at any time.

---

## Quick Start

1. Make sure **Python 3.10+** is installed.
2. Copy `mod_menu.py` and `mod_menu.bat` from either `first_frights/` or `spooky_swamp/` into your game's root folder (right next to `Scooby.exe` / `Scooby2.exe`).
3. Close the game if it is running, then double-click `mod_menu.bat` (or run `python mod_menu.py`).
4. Toggle any mods (`1`, `2`, `8`...) and/or pick a hidden developer level (`L1`, `L2`...), then press **`A`** to save to `pc/Packfile.dat` (or **`R`** to restore clean vanilla settings).

---

## Hidden Developer Levels Included

### Scooby-Doo! First Frights (`first_frights/`)
Select `L1`–`L5`, apply with `A`, then enter **Episode 1 -> Level 1 (`E1_L1`)** in-game:

| Code | Internal Name | Description |
| :--- | :--- | :--- |
| `L1` | `Cutting_Room` | Internal cutscene tester room (4 Episode levers wired to `CutsceneTester_Episode1`–`4`, fire hydrants, and loop toggle postbox) |
| `L2` | `War_Room` | Combat and enemy test arena — contains the working cut enemy **`Enemy_WalkingChangeroom`** |
| `L3` | `Puzzle_Test` | Interactive mechanics test room (trampolines, Velma terminals, grapple pads, Scooby doors, Conan switches, arena gates) |
| `L4` | `LSW_test` | Early engine prototype sandbox (moving test platforms, hiding spot, costume chest) |
| `L5` | `StreamingTest` | Level streaming and region-loading test map (`StreamTest`) |
| `L0` | *(Vanilla)* | Restores normal Episode 1 Level 1 |

### Scooby-Doo! and the Spooky Swamp (`spooky_swamp/`)
Select `L1`–`L3`, apply with `A`, then load into the **Swamp** hub (**Continue** or **New Game**):

| Code | Internal Name | Description |
| :--- | :--- | :--- |
| `L1` | `DOJO` | Training room with all `S-C-O-O-B-Y` letter & sandwich pickups, dev grids, and the **`GENLever_FightClub`** lever (`DOJO_FightClub`) |
| `L2` | `Materials` | Multi-floor physics & surface material test gallery (`MATCloth`, `MATMetal`, `MATSlippery`, etc.) with teleporters |
| `L3` | `Puzzle` | Large 10-room color-coded puzzle hub (`Red`/`Blue`/`Green`/`Yellow` Up & Down, plus `Puzzle_GuessWho` and `Puzzle_MysteryMachine`) |
| `L0` | *(Vanilla)* | Restores normal Swamp hub |

> **Tip for Spooky Swamp autosave:** `Scooby2.exe` opens `Documents\My Games\Scooby2\Save_ProfileX.bin` with `OPEN_EXISTING`. Use an existing save slot (e.g. **Continue** on Profile 1) when visiting hidden developer worlds so item pickups don't trigger "Save failed" prompts.

---

## Native Mods

### First Frights (`17` mods)
* **God Mode** — `MaxCourage = 9999`, instant courage regen (`0.0s`), no fall damage, no respawn courage penalty
* **Infinite Scooby Snacks** — `500` per snack, `5,000` per gold packet, `50,000` per medallion, zero snack loss on death
* **Snack Magnet** — increases pickup pull radius from `1.5m` to `12.0m`
* **Hidden Dev Cheat Menu** — enables pause region select, opens the dev cheat menu on quit, and clears `m_bTestLevelOnly`
* **Unlock All Inventory Clues** (`m_bUnlockAllInventoryClues`)
* **One-Hit KO** — `50x` player combo/air/charged attack damage multipliers
* **Super Jump** — `2.2x` jump and double-jump height
* **Super Speed** — `2x` running speed (patches root-motion animation multipliers including Scooby's per-character overrides)
* **Moon Gravity** — changes global `EntityStaticPhysicsConstants.m_v4Gravity.y` from `-30.0` to `-11.0`
* **Omni-Character** — grants every playable character all puzzle abilities (dog doors, terminals, grapple, climb, push/pull, switches)
* **Camera Tuning** — higher camera angle, faster tracking, disables ground-slam camera shake
* **Neon Ghost Outlines** — sets `EntityLevel.m_uOutlineColour` to neon green (`0xFF00FF44`)
* **Photo Mode** — hides the entire HUD (`m_bDebugDisableHUD`)
* **XYZ Coordinates & RAM Overlay**
* **Dev Debug Visuals** — renders collision spheres, invisible area triggers, and AI actor states
* **Skip All Cutscenes** (`m_bDebugDisableCutScenes`)
* **Plague Mode** — enables the hidden developer flag `m_bPlagueMode`: bumping into any character or enemy triggers full knockback physics (`m_fCharacterToCharacterImpulseStrengthModifier = 5.0`) like bowling pins

### Spooky Swamp (`13` mods)
* **God Mode**, **Snack Magnet**, **Hidden Dev Cheat Menu** (with `m_bDebugLoadObjectivesFromCheatMenu`), **Unlock All Case Files**, **Auto-Complete Jigsaw Puzzles**, **Super Jump**, **Super Speed**, **Moon Gravity**, **Photo Mode (Hide HUD)**, **XYZ Coordinates + FPS Worm Graph + RAM**, **Skip Cutscenes & ShoutOut Pop-ups**, **Dev Debug Visuals**, and **Plague Mode**.

---

## CLI Usage

Both scripts also work non-interactively from the command line:

```bash
# Show active mods and level redirect
python mod_menu.py --status

# Enable mods and redirect to War_Room (First Frights)
python mod_menu.py --enable god_mode super_speed --level War_Room

# Enable mods and redirect to DOJO (Spooky Swamp)
python mod_menu.py --enable god_mode moon_gravity --level DOJO

# Point to a custom Packfile.dat path
python mod_menu.py --packfile "D:/Games/ScoobyDoo/pc/Packfile.dat" --status

# Restore clean vanilla EntityTemplate
python mod_menu.py --reset
```

---

## Bonus Tip: Reopen Display Settings

Both games support an official command-line flag to reopen the first-launch graphics configuration window:

```bash
Scooby.exe --config
Scooby2.exe --config
```

---

## How It Works

* `pc/Packfile.dat` uses a `PAK\0` header with a sorted 32-bit hash table pointing to 64-byte-aligned `!ZLS` (`zlib`) compressed `.hnk` archives.
* Both games store all global static entity schemas, default values, physics vectors, character constants, and `EntityStaticLevelDescriptor` entries inside a single `EntityTemplate` HNK (`0xefc695cd`, chunk `0x41008`, 20-byte property stride in *First Frights* and 24-byte stride in *Spooky Swamp*).
* The tool patches values in-place inside `EntityTemplate` without shifting any internal offsets, recompresses that single ~35 KB entry, and updates its table entry in `Packfile.dat`.

## Disclaimer

This repository contains **only original Python scripts** and no copyrighted game files or assets. Always keep a backup of your game files before modding. Licensed under the [MIT License](LICENSE).
