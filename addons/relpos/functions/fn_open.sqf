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

// add what is selected in Eden and start with the first new class
if (is3DEN) then {
    private _classes = GVAR(session) get "classes";
    private _count = count _classes;
    { _classes pushBackUnique typeOf _x } forEach (get3DENSelected "object");
    if (count _classes > _count) then { GVAR(session) set ["index", _count] };
};

(findDisplay ([46, 313] select is3DEN)) createDisplay QGVAR(display);
