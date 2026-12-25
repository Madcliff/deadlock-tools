"""python -m deadlock_tools <tool> [options]      (run a tool with -h for its own help)

tools:
  config    show or save the source folders, DLL file, and work folder
  xor       decrypt / encrypt ship bundles
  weapons   edit a ship bundle: turrets, carrier/munition slots, systems, abilities
  shipdb    read and edit the ship / munition / research / commander tables in the level files
  commanders  view and edit the commander skill tree: branches, unlock ranks, prerequisites, tiers
  missions  view and edit story missions: enemy ships, map location, rewards; copy a mission
  campaigns  make campaigns of your own: missions in order, starting fleets, starting resources
  dll       patch Assembly-CSharp.dll (max rank, command nodes, munition load, repair shortcuts)
  ui        adjust game UI assets for ships with expanded slot lists
  install   put the work folder's files into the game, or undo that
  mod       export, preview, and stage mod packages
  backups   undo saves: list the backups and put their files back
  gui       the graphical editor in your web browser (all of the above as forms)

Results continue in the configured work folder's BSG_Data tree; edits stack until you pass --fresh.
"""
import importlib
import sys

TOOLS = {
    "config": ("deadlock_tools.config", "config_main"),
    "xor": ("deadlock_tools.bundle_xor", "main"),
    "weapons": ("deadlock_tools.weapons", "main"),
    "shipdb": ("deadlock_tools.shipdb", "main"),
    "commanders": ("deadlock_tools.commander_cli", "main"),
    "missions": ("deadlock_tools.mission_cli", "main"),
    "campaigns": ("deadlock_tools.campaign_cli", "main"),
    "dll": ("deadlock_tools.dll", "main"),
    "ui": ("deadlock_tools.ui", "main"),
    "install": ("deadlock_tools.game_install", "main"),
    "backups": ("deadlock_tools.backups", "main"),
    "mod": ("deadlock_tools.modpack", "main"),
    "dllbuild": ("deadlock_tools.dll_build", "main"),     # the DLL build steps the other tools run
    "gui": ("deadlock_tools.editor", "main"),
}


def safe_output():
    """Never crash on a character the console cannot show. A Windows console (cp1252) cannot encode e.g. "→", and
    printing one raised UnicodeEncodeError: `DeadlockTools.exe weapons -h` failed in 0.6.3-0.6.4. Such characters are
    printed as "?" instead; the encoding itself is left alone so the editor still reads tool output as before."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            try:
                reconfigure(errors="replace")
            except (ValueError, OSError):
                pass


def main(argv=None):
    safe_output()
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        from deadlock_tools import launcher
        if launcher.clicked():
            argv = ["gui", "--reuse"]
    if not argv or argv[0] in ("-h", "--help", "help"):
        print(__doc__.strip())
        return 0
    name = argv.pop(0)
    if name not in TOOLS:
        print("unknown tool %r\n\n%s" % (name, __doc__.strip()), file=sys.stderr)
        return 2
    mod, func = TOOLS[name]
    sys.argv = ["deadlock " + name] + argv
    return getattr(importlib.import_module(mod), func)() or 0


if __name__ == "__main__":
    sys.exit(main())
