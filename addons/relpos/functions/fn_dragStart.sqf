#include "..\script_component.hpp"

/*
* Author: Zorn
* Takes hold of the axis or ring at a screen position.
*
* Arguments:
* 0: Screen position <ARRAY>
*
* Return Value:
* Something to hold found <BOOL>
*
* Example:
* [getMousePosition] call mum_relpos_fnc_dragStart
*
* Public: No
*/

params ["_screen"];

private _handle = [_screen] call FUNC(getHandleAt);
if (_handle < 0) exitWith { false };

(+((call FUNC(getPoints)) select GVAR(active))) params ["_offset", "_rotation"];
private _grip = if (_handle < 3) then {
    [AXES select _handle, _offset, _screen] call FUNC(getAxisOffset)
} else {
    [_handle, _rotation, _offset, _screen] call FUNC(getRingAngle)
};
if (isNil "_grip") exitWith { false };

GVAR(handleDrag) = [_handle, _offset, _rotation, _grip];
// out of the edit fields, or the one with the focus keeps its old text
ctrlSetFocus (TOOL_DISPLAY displayCtrl IDC_NEXT);
true
