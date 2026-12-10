#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Returns who found an intel item, in the order of the finds.
* Usually one entry. More than one if the intel was not shared with everyone - for example "SIDE", and a unit of another side found it as well.
* Units that received the intel through its "Share With" option are not finders.
*
* Locality: Any machine. Reads public data set by the server - on clients, it can lag behind the server for a moment.
*
* Arguments:
* 0: _intel     <OBJECT|STRING>
*           Intel object, variable name of the intel object, or intel id. See MUM_intel_fnc_getIntelId.
*
* Return Value:
* Finds, empty if not found or unknown intel <ARRAY>
*    Each: [Finder <OBJECT>, Name of the finder <STRING>, CBA_missionTime of the find <NUMBER>]
*    The finder can be objNull once the player has disconnected - the name stays.
*
* Example:
* [intel_depot_ledger] call MUM_intel_fnc_getIntelFinders;
*
* Public: Yes
*/

params [ ["_intel", "", [objNull, ""]] ];

private _id = [_intel] call FUNC(getIntelId);
if (_id isEqualTo "") exitWith { [] };

private _intelData = missionNamespace getVariable [_id, objNull];
if (isNull _intelData) exitWith { [] };

+(_intelData getVariable ["foundLog", []])
