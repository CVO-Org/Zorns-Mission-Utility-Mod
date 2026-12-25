# MUM Intel Props
Objects made to be found: props for the intel items of [MUM Intel](../intel/readme.md). They work without it as well, as decoration.

In the editor and in Zeus under `MUM - Intel Props`. Sync one to an intel module like any other object.

| Object             | Models                                             | Textures                         |
| ------------------ | -------------------------------------------------- | -------------------------------- |
| Journal (Personal) | Soft leather with strap, hard cover with elastic band | Brown, black, worn and bloodstained |
| Field Pad          | Wire spiral, glued with cloth tape                 | Olive, sand, worn                |
| Letter             | Envelope with pointed flap, long envelope          | White, brown paper, airmail      |
| Note               | Folded sheet, torn page                            | Squared, yellowed, bloodstained  |
| Clipboard          | Thin board, form box                               | Brown, olive, black with bloodstained paper |
| Tape Recorder      | Dictaphone, portable cassette recorder             | Black, silver, worn              |
| Cassette           | Compact cassette, micro cassette, each in its case | White, red, worn                 |
| Ledger             | Thick account book, wide cash book                 | Green, red, worn and bloodstained |
| Duty Log           | Radio log, vehicle log                             | Olive, grey, worn and bloodstained |
| Photo              | Print with white border, instant picture           | Trucks on a road, guarded warehouse, meeting at a car |
| Identity Papers    | Booklet, laminated card                            | Green, red, worn, each with another portrait |
| Pager              | Text pager, small pager                            | Black, grey, worn                |
| Mobile Phone       | Heavy phone, small phone with telescopic antenna   | Black, grey, worn                |

The writing on them can't be read and belongs to no language, and there are no names or emblems, so they fit any side.


## Attributes

Double-click an object in the editor:

| Attribute | Values                         |
| --------- | ------------------------------ |
| Model     | Random, or one of its models   |
| Texture   | Random, or one of its textures |
| State     | Random, closed or open         |
| Writing   | Automatic, illegible handwriting or empty pages |
| Drawing   | Automatic, sketch, none or own texture |
| Display   | Automatic, numbers or empty: what pager and phone show once they are lit |
| Own Picture | Only photo and identity papers: path of a square texture that replaces the picture |
| Drawing Texture | Path of the own texture: transparent background, twice as wide as high. Files of a mod start with a backslash, all others are files of the mission |

Model, Texture and State are `Random` by default: the server picks when the object is created, so all players see the same. The editor shows the first model and texture, closed.

Writing and Drawing only exist where there is room for them: journal, field pad, note and clipboard have both, letter, ledger, duty log, photo and identity papers only the writing. Tape recorder and cassette have neither.

The photo and the laminated card turn over instead of opening: closed, the photo shows its picture and the card its back.

A closed object opens while a player examines it as intel. It closes again when the last player stops, and stays open once somebody has found the intel.


## Writing

Synced to an intel module, an object with pages shows the text of the intel on them. `Intel Item - Basic` and `Intel Item - Handwritten Note` write only their text, without the grey description. The other modules write their whole content without its formatting. Without a text the pages show illegible handwriting and a sketch.

- The text is written in the largest of four sizes with which it fits on the pages. What is still too long ends with `...`; the map entry always has the full text.
- With `Automatic`, the sketch is only there with the illegible handwriting. With a drawing, the text ends above it.
- **The text can be read whenever the object is open**, also by players who don't have the intel yet. Set State to `Closed`, or Writing to `Illegible handwriting`, to keep it secret until somebody examines it. The torn page of the note has no closed state and can always be read: choose the folded sheet for a secret.


## Photo

Sync the photo to `Intel Item - Photo`:

- Photo Source `OBJECT`: the map entry shows the picture of the prop.
- `CUSTOM` and `CUSTOM_MISSION`: the prop shows the image of the module, too. Use a square texture; the print shows the middle 70 % of its height, the instant picture all of it.
- The note for the backside is written on the back of the photo.


## Scripting

```sqf
// object, model, texture, state. "RANDOM" picks one, "" keeps the current one. Global effect, run it on one machine
[_journal, "elastic", "blood", "open"] call mum_intel_props_fnc_setLook;

// object, text, drawing ("AUTO", "SKETCH", "NONE" or a path). Server only, global effect
[_journal, "14.03.<br/>The white truck came again.", "images\my_drawing_ca.paa"] call mum_intel_props_fnc_setText;

// object, path of a square texture, "" for the prop's own one. Photo and identity papers. Global effect, run it on one machine
[_photo, "images\bridge_co.paa"] call mum_intel_props_fnc_setPicture;
```

| Class                              | Model                    | Texture                      |
| ---------------------------------- | ------------------------ | ---------------------------- |
| `mum_intel_props_journal_personal` | `strap`, `elastic`       | `brown`, `black`, `blood`    |
| `mum_intel_props_notepad`          | `spiral`, `glued`        | `olive`, `sand`, `worn`      |
| `mum_intel_props_letter`           | `pointed`, `straight`    | `white`, `kraft`, `airmail`  |
| `mum_intel_props_note`             | `folded`, `torn`         | `squared`, `plain`, `blood`  |
| `mum_intel_props_clipboard`        | `board`, `box`           | `brown`, `olive`, `black`    |
| `mum_intel_props_recorder`         | `dictaphone`, `cassette` | `black`, `silver`, `worn`    |
| `mum_intel_props_cassette`         | `compact`, `micro`       | `white`, `red`, `worn`       |
| `mum_intel_props_ledger`           | `bound`, `wide`          | `green`, `red`, `worn`       |
| `mum_intel_props_logbook`          | `radio`, `vehicle`       | `olive`, `grey`, `worn`      |
| `mum_intel_props_photo`            | `print`, `instant`       | `vehicle`, `building`, `meeting` |
| `mum_intel_props_idcard`           | `booklet`, `card`        | `green`, `red`, `worn`       |
| `mum_intel_props_pager`            | `text`, `numeric`        | `black`, `grey`, `worn`      |
| `mum_intel_props_phone`            | `heavy`, `slim`          | `black`, `grey`, `worn`      |

The state is `closed` or `open`.

Any object of any mod can open in the intel action: give its `CfgVehicles` class `mum_intel_animation = "<animation source>";` (0 = closed, 1 = open).


## Models

The models and textures are made by scripts, not by hand: every object has a script with its name, e.g. `python tools\models\letter.py`. Change the script and run it again, then check with `tools\models\check_p3d.py`. `hemtt launch default propshots` takes pictures of every look and checks the animation in the game.
