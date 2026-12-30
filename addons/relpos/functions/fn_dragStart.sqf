#include "..\script_component.hpp"

/*
* Author: Zorn
* Takes hold of the axis at a screen position.
*
* Arguments:
* 0: Screen position <ARRAY>
*
* Return Value:
* Axis found <BOOL>
*
* Example:
* [getMousePosition] call mum_relpos_fnc_dragStart
*
* Public: No
*/

params ["_screen"];

private _axis = [_screen] call FUNC(getAxisAt);
if (_axis < 0) exitWith { false };

private _origin = +((call FUNC(getPoints)) select GVAR(active) select 0);
private _grip = [AXES select _axis, _origin, _screen] call FUNC(getAxisOffset);
if (isNil "_grip") exitWith { false };

GVAR(axisDrag) = [_axis, _origin, _grip];
// out of the edit fields, or the one with the focus keeps its old text
ctrlSetFocus (TOOL_DISPLAY displayCtrl IDC_NEXT);
true
