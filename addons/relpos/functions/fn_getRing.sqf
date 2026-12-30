#include "..\script_component.hpp"

/*
* Author: Zorn
* The circle that turns one of the values of a rotation, in the space of the target.
* The pitch ring turns with the yaw, the roll ring with both, so each ring changes only its own value.
*
* Arguments:
* 0: 3: pitch, 4: roll, 5: yaw <NUMBER>
* 1: Rotation [pitch, roll, yaw] <ARRAY>
*
* Return Value:
* [axis, direction of 0 degrees, direction of 90 degrees], the value grows with the angle <ARRAY>
*
* Example:
* [5, [0, 0, 90]] call mum_relpos_fnc_getRing
*
* Public: No
*/

params ["_index", "_rotation"];
_rotation params ["_pitch", "", "_yaw"];

private _ring = switch (_index) do {
    case 3: { [[cos _yaw, -(sin _yaw), 0], [sin _yaw, cos _yaw, 0]] };
    case 4: { [_pitch, 0, _yaw] call FUNC(getVectors) };
    default { [[0, 0, -1], [0, 1, 0]] };
};
_ring params ["_axis", "_zero"];
[_axis, _zero, _axis vectorCrossProduct _zero]
