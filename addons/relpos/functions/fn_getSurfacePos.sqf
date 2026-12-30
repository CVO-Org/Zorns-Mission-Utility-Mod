#include "..\script_component.hpp"

/*
* Author: Zorn
* First point where a ray hits an object. Everything else in the way is ignored.
*
* Arguments:
* 0: Target <OBJECT>
* 1: Start, ASL <ARRAY>
* 2: Direction <ARRAY>
*
* Return Value:
* Position ASL, empty array without a hit <ARRAY>
*
* Example:
* [_truck, getPosASL get3DENCamera, screenToWorldDirection getMousePosition] call mum_relpos_fnc_getSurfacePos
*
* Public: No
*/

params ["_target", "_start", "_direction"];

private _end = _start vectorAdd (_direction vectorMultiply 1000);

// each geometry has gaps, a single one can miss the near side: take the closest hit of all three
private _hits = [];
{
    {
        _x params ["_pos", "", "_object", "_parent"];
        if (_target in [_object, _parent]) then { _hits pushBack [_start vectorDistance _pos, _pos] };
    } forEach lineIntersectsSurfaces [_start, _end, objNull, objNull, true, -1, _x, "NONE"];
} forEach ["FIRE", "VIEW", "GEOM"];

if (_hits isEqualTo []) exitWith { [] };
_hits sort true;
_hits select 0 select 1
