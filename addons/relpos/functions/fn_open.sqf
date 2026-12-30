#include "..\script_component.hpp"

/*
* Author: Zorn
* Opens the tool, in the Eden Editor or in a singleplayer mission.
* The session (class list, positions, settings) is kept until the game is closed.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_open
*
* Public: No
*/

if (isMultiplayer && !is3DEN) exitWith { systemChat LLSTRING(onlyLocal) };

GVAR(session) = uiNamespace getVariable QGVAR(session);
if (isNil QGVAR(session)) then {
    GVAR(session) = createHashMapFromArray [
        ["classes", []],
        ["index", 0],
        ["points", createHashMap], // class or model: [[offset, [pitch, roll, yaw]], ...]
        ["saved", []],
        ["entry", "ace_refuel_hooks"],
        ["object", ""],
        ["step", 2],
        ["angle", 1],
        ["mode", 0], // positions per 0: class, 1: model
        ["format", 0]
    ];
    uiNamespace setVariable [QGVAR(session), GVAR(session)];
};

// start with what is selected in Eden
if (is3DEN && { (GVAR(session) get "classes") isEqualTo [] }) then {
    private _selected = (get3DENSelected "object") apply { typeOf _x };
    GVAR(session) set ["classes", _selected arrayIntersect _selected];
};

(findDisplay ([46, 313] select is3DEN)) createDisplay QGVAR(display);
