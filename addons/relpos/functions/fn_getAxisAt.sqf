#include "..\script_component.hpp"

/*
* Author: Zorn
* Which axis of the active position is at a screen position.
*
* Arguments:
* 0: Screen position <ARRAY>
*
* Return Value:
* 0: x, 1: y, 2: z, -1: none <NUMBER>
*
* Example:
* [getMousePosition] call mum_relpos_fnc_getAxisAt
*
* Public: No
*/

params ["_screen"];

private _point = (call FUNC(getPoints)) param [GVAR(active), []];
if (_point isEqualTo [] || { isNull GVAR(target) }) exitWith { -1 };

private _fnc_toPixels = { [(_this select 0) / pixelW, (_this select 1) / pixelH, 0] };
private _toScreen = { worldToScreen ASLToAGL (GVAR(target) modelToWorldWorld _this) };
private _offset = _point select 0;
private _start = _offset call _toScreen;
if (_start isEqualTo []) exitWith { -1 };
_start = _start call _fnc_toPixels;
private _mouse = _screen call _fnc_toPixels;

private _best = -1;
private _bestDistance = 10; // pixels
{
    private _end = (_offset vectorAdd (_x vectorMultiply AXIS_LENGTH)) call _toScreen;
    if (_end isEqualTo []) then { continue };
    private _line = (_end call _fnc_toPixels) vectorDiff _start;
    private _length = vectorMagnitude _line;
    if (_length < 10) then { continue };

    // the start is left out: a click close to the position places it
    private _along = ((_mouse vectorDiff _start) vectorDotProduct _line) / _length ^ 2;
    if (_along < 0.2 || { _along > 1.1 }) then { continue };
    private _distance = _mouse vectorDistance (_start vectorAdd (_line vectorMultiply _along));
    if (_distance < _bestDistance) then {
        _best = _forEachIndex;
        _bestDistance = _distance;
    };
} forEach AXES;

_best
