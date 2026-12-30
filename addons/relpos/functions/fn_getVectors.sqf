#include "..\script_component.hpp"

/*
* Author: Zorn
* Direction and up vector for a rotation, in the space of the target.
*
* Arguments:
* 0: Pitch, nose up <NUMBER>
* 1: Roll, to the right <NUMBER>
* 2: Yaw, clockwise <NUMBER>
*
* Return Value:
* [vectorDir, vectorUp] <ARRAY>
*
* Example:
* [0, 0, 90] call mum_relpos_fnc_getVectors
*
* Public: No
*/

params ["_pitch", "_roll", "_yaw"];

private _dir = [sin _yaw * cos _pitch, cos _yaw * cos _pitch, sin _pitch];
private _up = [-(sin _yaw) * sin _pitch, -(cos _yaw) * sin _pitch, cos _pitch];
private _right = _dir vectorCrossProduct _up;

[_dir, (_up vectorMultiply cos _roll) vectorAdd (_right vectorMultiply sin _roll)]
