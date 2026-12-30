#include "..\script_component.hpp"

/*
* Author: Zorn
* Moves the camera to the current view.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_updateCamera
*
* Public: No
*/

GVAR(view) params ["_distance", "_bearing", "_elevation", "_focus"];

// from the focus to the camera
private _direction = [sin _bearing * cos _elevation, cos _bearing * cos _elevation, sin _elevation];
private _up = [-(sin _bearing) * sin _elevation, -(cos _bearing) * sin _elevation, cos _elevation];

GVAR(camera) setPosASL (GVAR(scene) vectorAdd _focus vectorAdd (_direction vectorMultiply _distance));
GVAR(camera) setVectorDirAndUp [_direction vectorMultiply -1, _up];
