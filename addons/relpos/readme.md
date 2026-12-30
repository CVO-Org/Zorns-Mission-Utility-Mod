# Relative Positions

Eden Editor tool to find positions on vehicles and other objects and export them for configs and scripts. Works through a whole list of classes.

## How to Use
1. Eden menu bar > `Tools` > `Relative Positions`. Objects that are selected in Eden are added to the list, every time the tool is opened.
2. Fill the class list: copy classnames or paths of models (`.p3d`) to the clipboard and `Paste List from Clipboard` (commas, spaces, lines or an SQF array), or search and add single classes.
3. Enter the name of the config property. For a point leave `Object class` empty, for something that is attached enter its classname.
4. Click on the model to place the position, then fine-tune it with the buttons or typed values. `New` adds another position to the same class.
5. `Save & Next` goes to the next class. After the last one the entries of all saved classes are copied; `Copy All Saved` does that at any time.

| Mouse | |
|---|---|
| Left click | place |
| Left drag on an axis | move along the axis |
| Left drag on a ring | turn the object: pitch red, roll green, yaw blue |
| Right drag | rotate the view |
| Middle drag or Shift + right drag | move the view |
| Wheel | zoom |

## Positions per Class or per Model
`Positions per: Model (p3d)` stores the positions for the model instead of the class. All classes with the same model share them and are done with one `Save & Next`.
- Config: only the classes that bring in the model get the entry, and those that have their own value of it. All others inherit it, also classes further down that use another model. This looks at everything that is loaded, so start the game with the mods you write the config for.
- SQF: the path of the model instead of the class, in the spelling of `getModelInfo`.

## Formats
- **Config, list of positions:** `ace_refuel_hooks[] = {{0.380, -3.170, -0.700}};` inside the class, ready for `CfgVehicles`
- **Config, single position:** `entry[] = {0.380, -3.170, -0.700};`, a list if the class has several
- **SQF:** `["class", [positions]]` per class
- **attachTo:** script lines

With an object class each position is `{position, vectorDir, vectorUp}`.

## Notes
- Every saved class is also written to the RPT (`[MUM][relpos]`).
- The list and all positions are kept until the game is closed.
- Positions are in the model space of the target, for `attachTo` without a memory point and for `modelToWorld`.
- Clicks hit the collision model, which can be slightly off the visible surface.
