#include "..\script_component.hpp"

/*
* Author: Zorn
* Puts the active position where a point of the screen shows the target.
*
* Arguments:
* 0: Screen position <ARRAY>
*
* Return Value:
* Hit <BOOL>
*
* Example:
* [getMousePosition] call mum_relpos_fnc_placeAt
*
* Public: No
*/

params ["_screen"];

if (isNull GVAR(target)) exitWith { false };

private _pos = [GVAR(target), getPosASL GVAR(camera), screenToWorldDirection _screen] call FUNC(getSurfacePos);
private _status = TOOL_DISPLAY displayCtrl IDC_STATUS;
if (_pos isEqualTo []) exitWith {
    _status ctrlSetText LLSTRING(noSurface);
    false
};
_status ctrlSetText "";

private _offset = GVAR(target) vectorWorldToModel (_pos vectorDiff (GVAR(target) modelToWorldWorld [0, 0, 0]));
private _points = call FUNC(getPoints);
if (GVAR(active) < count _points) then {
    (_points select GVAR(active)) set [0, _offset];
} else {
    GVAR(active) = _points pushBack [_offset, [0, 0, 0]];
};

// out of the edit fields, or the one with the focus keeps its old text
ctrlSetFocus (TOOL_DISPLAY displayCtrl IDC_NEXT);
call FUNC(refresh);
true
