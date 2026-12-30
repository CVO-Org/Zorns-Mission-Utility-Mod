#include "..\script_component.hpp"

/*
* Author: Zorn
* Where a screen position is along an axis through the active position: the point of the axis closest to the view ray.
*
* Arguments:
* 0: Direction of the axis <ARRAY>
* 1: Origin, in the space of the target <ARRAY>
* 2: Screen position <ARRAY>
*
* Return Value:
* Distance from the origin in m, nil when the view runs along the axis <NUMBER>
*
* Example:
* [[0, 0, 1], _offset, getMousePosition] call mum_relpos_fnc_getAxisOffset
*
* Public: No
*/

params ["_axis", "_origin", "_screen"];

private _direction = GVAR(target) vectorWorldToModel vectorNormalized screenToWorldDirection _screen;
private _camera = GVAR(target) vectorWorldToModel (getPosASL GVAR(camera) vectorDiff (GVAR(target) modelToWorldWorld [0, 0, 0]));

private _toOrigin = _origin vectorDiff _camera;
private _cos = _axis vectorDotProduct _direction;
private _divisor = 1 - _cos ^ 2;
if (_divisor < 0.001) exitWith { nil };

(_cos * (_direction vectorDotProduct _toOrigin) - (_axis vectorDotProduct _toOrigin)) / _divisor
