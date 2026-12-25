# MUM Intel Props
Objects made to be found: props for the intel items of [MUM Intel](../intel/readme.md). They work without it as well, as decoration.

In the editor and in Zeus under `MUM - Intel Props`. Sync one to an intel module like any other object.

| Object             | Models                                             | Textures                         |
| ------------------ | -------------------------------------------------- | -------------------------------- |
| Journal (Personal) | Soft leather with strap, hard cover with elastic band | Brown, black, worn and bloodstained |


## Attributes

Double-click an object in the editor:

| Attribute | Values                         |
| --------- | ------------------------------ |
| Model     | Random, or one of its models   |
| Texture   | Random, or one of its textures |
| State     | Random, closed or open         |

All of them are `Random` by default: the server picks when the object is created, so all players see the same. The editor shows the first model and texture, closed.

A closed object opens while a player examines it as intel. It closes again when the player aborts, and stays open once the intel has been found.


## Scripting

```sqf
// object, model, texture, state. "RANDOM" picks one, "" keeps the current one. Global effect, run it on one machine
[_journal, "elastic", "blood", "open"] call mum_intel_props_fnc_setLook;
```

| Model     | Texture | State    |
| --------- | ------- | -------- |
| `strap`   | `brown` | `closed` |
| `elastic` | `black` | `open`   |
|           | `blood` |          |

Any object of any mod can open in the intel action: give its `CfgVehicles` class `mum_intel_animation = "<animation source>";` (0 = closed, 1 = open).


## Models

The models and textures are made by scripts, not by hand: `python tools\models\journal_personal.py`. Change the script and run it again, then check with `tools\models\check_p3d.py`. `hemtt launch default propshots` takes pictures of every look and checks the animation in the game.
