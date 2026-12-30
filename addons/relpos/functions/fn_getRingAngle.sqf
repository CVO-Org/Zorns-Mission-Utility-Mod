#include "..\script_component.hpp"

/*
* Author: Zorn
* Where a screen position is on a ring around the active position.
*
* Arguments:
* 0: 3: pitch, 4: roll, 5: yaw <NUMBER>
* 1: Rotation the ring belongs to <ARRAY>
* 2: Center, in the space of the target <ARRAY>
* 3: Screen position <ARRAY>
*
* Return Value:
* Angle, nil when there is none <NUMBER>
*
* Example:
* [5, _rotation, _offset, getMousePosition] call mum_relpos_fnc_getRingAngle
*
* Public: No
*/

params ["_index", "_rotation", "_center", "_screen"];

([_index, _rotation] call FUNC(getRing)) params ["_axis", "_zero", "_quarter"];
private _direction = GVAR(target) vectorWorldToModel vectorNormalized screenToWorldDirection _screen;
private _camera = GVAR(target) vectorWorldToModel (getPosASL GVAR(camera) vectorDiff (GVAR(target) modelToWorldWorld [0, 0, 0]));
private _toCenter = _center vectorDiff _camera;

private _along = if (abs (_axis vectorDotProduct vectorNormalized _toCenter) > 0.2) then {
    // on the plane of the ring
    private _slope = _direction vectorDotProduct _axis;
    if (abs _slope < 0.01) then { -1 } else { (_toCenter vectorDotProduct _axis) / _slope }
} else {
    // seen from the side: on the front of a ball around the center
    private _closest = _toCenter vectorDotProduct _direction;
    private _miss = vectorMagnitude ((_direction vectorMultiply _closest) vectorDiff _toCenter);
    _closest - sqrt ((RING_RADIUS ^ 2 - _miss ^ 2) max 0)
};
if (_along <= 0) exitWith { nil };

private _hit = (_direction vectorMultiply _along) vectorDiff _toCenter;
(_hit vectorDotProduct _quarter) atan2 (_hit vectorDotProduct _zero)
