#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Checks if an intel item has been found.
* Without a unit: has anyone found it? With a unit: has it been shared with that unit - by its own find or by its "Share With" option?
*
* Locality: Any machine. Reads public data set by the server - on clients, it can lag behind the server for a moment.
*
* Arguments:
* 0: _intel     <OBJECT|STRING>
*           Intel object, variable name of the intel object, or intel id. See MUM_intel_fnc_getIntelId.
*
* 1: _unit      <OBJECT>  <OPTIONAL> <DEFAULT: objNull>
*           objNull: found by anyone. Unit: shared with this unit.
*
* Return Value:
* Found? false for unknown intel <BOOLEAN>
*
* Example:
* [intel_depot_ledger] call MUM_intel_fnc_isIntelFound;
* ["intel_depot_ledger", player] call MUM_intel_fnc_isIntelFound;
*
* Public: Yes
*/

params [
    ["_intel",  "",      [objNull, ""]],
    ["_unit",   objNull, [objNull]    ]
];

private _id = [_intel] call FUNC(getIntelId);
if (_id isEqualTo "") exitWith { false };

if (!isNull _unit) exitWith { [_unit, _id] call FUNC(hasBeenFoundByUnit) };

private _intelData = missionNamespace getVariable [_id, objNull];
if (isNull _intelData) exitWith { false };

(_intelData getVariable ["foundByUnit", []]) isNotEqualTo []
