#include "..\script_component.hpp"

/*
* Author: Zorn
* Draws the axes of the target at the active position: x red, y green, z blue.
* The one that is held or under the mouse is yellow.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_draw
*
* Public: No
*/

private _point = (call FUNC(getPoints)) param [GVAR(active), []];
private _labels = [0, 1, 2] apply { TOOL_DISPLAY displayCtrl (IDC_AXIS + _x) };
if (_point isEqualTo [] || { isNull GVAR(target) }) exitWith {
    { _x ctrlShow false } forEach _labels;
};

private _offset = _point select 0;
private _start = ASLToAGL (GVAR(target) modelToWorldWorld _offset);
private _held = if (GVAR(axisDrag) isEqualTo []) then { [getMousePosition] call FUNC(getAxisAt) } else { GVAR(axisDrag) select 0 };
{
    // pure colors: anything else turns white when the scene is dark and the exposure high
    private _end = ASLToAGL (GVAR(target) modelToWorldWorld (_offset vectorAdd (_x vectorMultiply AXIS_LENGTH)));
    drawLine3D [_start, _end, ([_x, [1, 1, 0]] select (_forEachIndex isEqualTo _held)) + [1], 8];

    private _label = _labels select _forEachIndex;
    private _screen = worldToScreen _end;
    _label ctrlShow (_screen isNotEqualTo []);
    if (_screen isNotEqualTo []) then {
        _label ctrlSetPosition _screen;
        _label ctrlCommit 0;
    };
} forEach AXES;
