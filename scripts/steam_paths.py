"""Steam-/Spielpfade portabel finden - keine hartkodierten Pfade mehr.

Linux: ~/.steam/steam/steamapps/common (und .local/share/Steam)
Windows: C:\\Program Files (x86)\\Steam\\steamapps\\common

Valve-Tools:
  Linux   bin/linux32/vbsp_linux  (braucht LD_LIBRARY_PATH auf linux32)
  Windows bin/vbsp.exe
"""
import os
import sys


def steam_common_candidates():
    """Mögliche steamapps/common-Ordner, plattformübergreifend."""
    cands = []
    home = os.path.expanduser("~")
    # Linux: nativer Steam, Symlink ~/.steam, Flatpak (~/.var/app)
    for base in (
        os.path.join(home, ".steam", "steam", "steamapps", "common"),
        os.path.join(home, ".local", "share", "Steam", "steamapps", "common"),
        os.path.join(home, ".var", "app", "com.valvesoftware.Steam",
                     ".local", "share", "Steam", "steamapps", "common"),
    ):
        cands.append(base)
    # Windows
    for base in (
        r"C:\Program Files (x86)\Steam\steamapps\common",
        r"C:\Program Files\Steam\steamapps\common",
    ):
        cands.append(base)
    return cands


def find_game_common(short="Portal 2"):
    """Ersten existierenden common-Ordner mit dem Spiel zurückgeben."""
    for base in steam_common_candidates():
        p = os.path.join(base, short)
        if os.path.isdir(p):
            return p
    return None


def game_paths(short="Portal 2"):
    """(game, bin, maps) für ein Spiel; bin ist der Ordner mit den Tools."""
    game = find_game_common(short)
    if not game:
        return None, None, None
    if sys.platform.startswith("win"):
        bin_dir = os.path.join(game, "bin")
        maps = os.path.join(game, "portal2", "maps") if "Portal 2" in game \
            else os.path.join(game, "portal", "maps")
        return game, bin_dir, maps
    # Linux: Tools liegen unter bin/linux32 als *_linux
    bin_dir = os.path.join(game, "bin", "linux32")
    maps = os.path.join(game, "portal2", "maps") if "Portal 2" in game \
        else os.path.join(game, "portal", "maps")
    return game, bin_dir, maps


def tool_exe(game, bin_dir, tool):
    """Vollständiger Pfad zur Valve-Tool-Binary (vbsp/vvis/vrad)."""
    if sys.platform.startswith("win"):
        return os.path.join(bin_dir, tool + ".exe")
    return os.path.join(bin_dir, tool + "_linux")


def tool_env(bin_dir):
    """Umgebung für Tool-Aufrufe (Linux braucht die 32-bit-libs)."""
    env = dict(os.environ)
    if not sys.platform.startswith("win"):
        env["LD_LIBRARY_PATH"] = bin_dir + os.pathsep + env.get(
            "LD_LIBRARY_PATH", "")
    return env


def p2_paths():
    """Portal-2-Pfade: (bin, game, maps). Keiner davon hartkodiert."""
    game, bin_dir, maps = game_paths("Portal 2")
    return bin_dir, game, maps


def p1_paths():
    """Portal-1-Pfade: (bin, game, maps)."""
    game, bin_dir, maps = game_paths("Portal")
    return bin_dir, game, maps