#include "..\script_component.hpp"

/*
* Author: Zorn
* Mouse on the scene: left click places, left drag on an axis moves along it, right drag rotates, middle drag moves, the wheel zooms.
*
* Arguments:
* 0: Event name <STRING>
* 1: Event arguments <ARRAY>
*
* Return Value:
* None
*
* Example:
* ["MouseZChanged", _this] call mum_relpos_fnc_onMouse
*
* Public: No
*/

params ["_event", "_args"];

private _mouse = getMousePosition;
_mouse params ["_x1", "_y1"];

if (_event isEqualTo "MouseButtonUp") exitWith {
    GVAR(drag) = [];
    GVAR(axisDrag) = [];
};

if (_event isEqualTo "MouseMoving") exitWith {
    if (GVAR(axisDrag) isNotEqualTo []) exitWith { [_mouse] call FUNC(dragMove) };
    if (GVAR(drag) isEqualTo []) exitWith {};
    GVAR(drag) params ["_button", "_last"];
    GVAR(drag) set [1, _mouse];
    private _dX = _x1 - (_last select 0);
    private _dY = _y1 - (_last select 1);
    GVAR(view) params ["_distance", "_bearing", "_elevation", "_focus"];

    if (_button isEqualTo 1) then {
        GVAR(view) set [1, (_bearing + _dX * 180) % 360];
        GVAR(view) set [2, (_elevation + _dY * 120) max -89 min 89];
    } else {
        private _up = vectorUp GVAR(camera);
        private _right = vectorDir GVAR(camera) vectorCrossProduct _up;
        GVAR(view) set [3, _focus vectorAdd (_right vectorMultiply (-_dX * _distance)) vectorAdd (_up vectorMultiply (_dY * _distance))];
    };
    call FUNC(updateCamera);
};

// the panels handle their own clicks and wheel
if (_x1 < safeZoneX + LEFT_W * GRID_X || { _x1 > safeZoneX + safeZoneW - RIGHT_W * GRID_X }) exitWith {};

if (_event isEqualTo "MouseZChanged") exitWith {
    GVAR(view) set [0, ((GVAR(view) select 0) * (0.9 ^ (_args select 1))) max 0.3 min 1000];
    call FUNC(updateCamera);
};

private _button = _args select 1;
if (_button isNotEqualTo 0) exitWith { GVAR(drag) = [_button, _mouse] };
if !([_mouse] call FUNC(dragStart)) then { [_mouse] call FUNC(placeAt) };
