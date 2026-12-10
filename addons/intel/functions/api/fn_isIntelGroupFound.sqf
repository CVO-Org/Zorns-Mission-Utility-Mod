#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Checks if every intel item of an intel group has been found.
* Without a unit: has every item been found by anyone? With a unit: has every item been shared with that unit?
*
* Locality: Any machine. Reads public data set by the server - on clients, it can lag behind the server for a moment.
*
* Arguments:
* 0: _intelGroup    <STRING>
*           Name of the intel group, as set in the module or MUM_intel_fnc_createIntel. Case sensitive.
*
* 1: _unit          <OBJECT>  <OPTIONAL> <DEFAULT: objNull>
*           objNull: found by anyone. Unit: shared with this unit.
*
* Return Value:
* Fully found? false for an unknown or empty group, and for "" <BOOLEAN>
*
* Example:
* ["Bomb Makers Hideout"] call MUM_intel_fnc_isIntelGroupFound;
* ["Bomb Makers Hideout", player] call MUM_intel_fnc_isIntelGroupFound;
*
* Public: Yes
*/

params [
    ["_intelGroup", "",      [""]       ],
    ["_unit",       objNull, [objNull]  ]
];

// Intel without a group name is not a group
if (_intelGroup isEqualTo "") exitWith { false };

private _ids = [_intelGroup] call FUNC(getIntelGroupIds);
if (_ids isEqualTo []) exitWith { false };

_ids findIf { !([_x, _unit] call FUNC(isIntelFound)) } == -1
