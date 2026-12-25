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
| Writing   | Automatic, illegible handwriting or empty pages |
| Drawing   | Automatic, sketch, none or own texture |
| Drawing Texture | Path of the own texture: transparent background, twice as wide as high. Files of a mod start with a backslash, all others are files of the mission |

Model, Texture and State are `Random` by default: the server picks when the object is created, so all players see the same. The editor shows the first model and texture, closed.

A closed object opens while a player examines it as intel. It closes again when the player aborts, and stays open once the intel has been found.


## Writing

Synced to an intel module, the journal shows the text of the intel on its pages. `Intel Item - Basic` and `Intel Item - Handwritten Note` write only their text, without the grey description. The other modules write their whole content without its formatting. Without a text the pages show illegible handwriting and a sketch.

- The text is written in the largest of four sizes with which it fits on both pages. What is still too long ends with `...`; the map entry always has the full text.
- With `Automatic`, the sketch is only there with the illegible handwriting. With a drawing, the text of the right page ends above it.
- **The text can be read whenever the journal is open**, also by players who don't have the intel yet. Set State to `Closed`, or Writing to `Illegible handwriting`, to keep it secret until somebody examines the journal.


## Scripting

```sqf
// object, model, texture, state. "RANDOM" picks one, "" keeps the current one. Global effect, run it on one machine
[_journal, "elastic", "blood", "open"] call mum_intel_props_fnc_setLook;

// object, text, drawing ("AUTO", "SKETCH", "NONE" or a path). Server only, global effect
[_journal, "14.03.<br/>The white truck came again.", "images\my_drawing_ca.paa"] call mum_intel_props_fnc_setText;
```

| Model     | Texture | State    |
| --------- | ------- | -------- |
| `strap`   | `brown` | `closed` |
| `elastic` | `black` | `open`   |
|           | `blood` |          |

Any object of any mod can open in the intel action: give its `CfgVehicles` class `mum_intel_animation = "<animation source>";` (0 = closed, 1 = open).


## Models

The models and textures are made by scripts, not by hand: `python tools\models\journal_personal.py`. Change the script and run it again, then check with `tools\models\check_p3d.py`. `hemtt launch default propshots` takes pictures of every look and checks the animation in the game.
