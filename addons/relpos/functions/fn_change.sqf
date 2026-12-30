#include "..\script_component.hpp"

/*
* Author: Zorn
* Moves or turns the active position.
*
* Arguments:
* 0: Axis: x, y, z, pitch, roll, yaw <NUMBER>
* 1: Value, in m or degrees <NUMBER>
* 2: Absolute instead of relative <BOOL> (default: false)
*
* Return Value:
* None
*
* Example:
* [2, 0.01] call mum_relpos_fnc_change
*
* Public: No
*/

params ["_axis", "_value", ["_absolute", false]];

private _point = (call FUNC(getPoints)) param [GVAR(active), []];
if (_point isEqualTo []) exitWith {};

private _values = _point select parseNumber (_axis > 2);
private _index = _axis % 3;
if (!_absolute) then { _value = (_values select _index) + _value };
_values set [_index, _value];
call FUNC(refresh);
