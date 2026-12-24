# Unreleased changes

- **Campaign refit** now works with your own ship pairs. Under DLL → Mechanics, **Refit pairs** sets which ship each ship can be refitted to; `dll mechanics --refit-pair FROM TO` does the same. The Jupiter and Mercury Mk II upgrades remain the default. The option is now called **Campaign ship refit**. Needs the rebuilt custom-module DLL; not yet tested in the game.
- Refitting a damaged ship to one with less hull or armour scales its damage down, so the refit cannot destroy it. Damage marks are removed by a refit.
