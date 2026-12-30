#include "..\script_component.hpp"

/*
* Author: Zorn
* Which handle of the active position is at a screen position: an axis or, for an object, a ring.
*
* Arguments:
* 0: Screen position <ARRAY>
*
* Return Value:
* 0: x, 1: y, 2: z, 3: pitch, 4: roll, 5: yaw, -1: none <NUMBER>
*
* Example:
* [getMousePosition] call mum_relpos_fnc_getHandleAt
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

if ((GVAR(session) get "object") isEqualTo "") exitWith { _best };

for "_index" from 3 to 5 do {
    ([_index, _point select 1] call FUNC(getRing)) params ["", "_zero", "_quarter"];
    private _last = [];
    for "_angle" from 0 to 360 step RING_STEP do {
        private _next = (_offset vectorAdd (_zero vectorMultiply (RING_RADIUS * cos _angle)) vectorAdd (_quarter vectorMultiply (RING_RADIUS * sin _angle))) call _toScreen;
        if (_next isNotEqualTo []) then { _next = _next call _fnc_toPixels };
        if (_last isNotEqualTo [] && { _next isNotEqualTo [] }) then {
            private _line = _next vectorDiff _last;
            private _along = ((_mouse vectorDiff _last) vectorDotProduct _line) / ((_line vectorDotProduct _line) max 0.001);
            private _distance = _mouse vectorDistance (_last vectorAdd (_line vectorMultiply (_along max 0 min 1)));
            if (_distance < _bestDistance) then {
                _best = _index;
                _bestDistance = _distance;
            };
        };
        _last = _next;
    };
};

_best
