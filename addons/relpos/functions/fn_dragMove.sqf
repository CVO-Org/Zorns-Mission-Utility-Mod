#include "..\script_component.hpp"

/*
* Author: Zorn
* Moves the active position along the axis that is held, in steps of 1 mm, or turns the object with the ring, in steps of 1 degree.
*
* Arguments:
* 0: Screen position <ARRAY>
*
* Return Value:
* None
*
* Example:
* [getMousePosition] call mum_relpos_fnc_dragMove
*
* Public: No
*/

params ["_screen"];
GVAR(handleDrag) params ["_handle", "_offset", "_rotation", "_grip"];

if (_handle < 3) exitWith {
    private _along = [AXES select _handle, _offset, _screen] call FUNC(getAxisOffset);
    if (isNil "_along") exitWith {};
    [_handle, round (((_offset select _handle) + _along - _grip) * 1000) / 1000, true] call FUNC(change);
};

private _angle = [_handle, _rotation, _offset, _screen] call FUNC(getRingAngle);
if (isNil "_angle") exitWith {};
private _value = round ((_rotation select (_handle - 3)) + _angle - _grip);
// -179 to 180
_value = _value - 360 * ceil ((_value - 180) / 360);
[_handle, _value, true] call FUNC(change);
