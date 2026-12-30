#include "..\script_component.hpp"

/*
* Author: Zorn
* Positions of the current entry. Changes to the returned array are kept.
*
* Arguments:
* None
*
* Return Value:
* [[offset, [pitch, roll, yaw]], ...] <ARRAY>
*
* Example:
* call mum_relpos_fnc_getPoints
*
* Public: No
*/

private _entry = (GVAR(session) get "classes") param [GVAR(session) get "index", ""];
if (_entry isEqualTo "") exitWith { [] };

private _points = GVAR(session) get "points";
private _key = [_entry] call FUNC(getKey);
// switched to models: start with what the class already has
if !(_key in _points) then { _points set [_key, +(_points getOrDefault [_entry, []])] };
_points get _key
