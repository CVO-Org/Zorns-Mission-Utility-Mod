#include "..\script_component.hpp"

/*
* Author: Zorn
* Moves the active position along the axis that is held, in steps of 1 mm.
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
GVAR(axisDrag) params ["_axis", "_origin", "_grip"];

private _along = [AXES select _axis, _origin, _screen] call FUNC(getAxisOffset);
if (isNil "_along") exitWith {};

[_axis, round (((_origin select _axis) + _along - _grip) * 1000) / 1000, true] call FUNC(change);
