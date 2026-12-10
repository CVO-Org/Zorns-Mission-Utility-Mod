#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Returns the intel id of an intel item.
* The intel item can be given as its object, as the variable name of its object (works after the object has been deleted) or as its intel id.
*
* Locality: Any machine. Reads public data set by the server - on clients, it can lag behind the server for a moment.
*
* Arguments:
* 0: _intel     <OBJECT|STRING>
*           Intel object, variable name of the intel object, or intel id (e.g. "mum_intel_0").
*
* Return Value:
* Intel ID, "" if no intel item matches <STRING>
*
* Example:
* [intel_depot_ledger] call MUM_intel_fnc_getIntelId;
* ["intel_depot_ledger"] call MUM_intel_fnc_getIntelId;
*
* Public: Yes
*/

params [ ["_intel", "", [objNull, ""]] ];

if (_intel isEqualType objNull) exitWith { _intel getVariable [QGVAR(id), ""] };

if (_intel isEqualTo "") exitWith { "" };

// Intel ID
if (_intel in ([QGVAR(catalog)] call EFUNC(catalog,getCatalog))) exitWith { _intel };

// Variable name of the intel object
(missionNamespace getVariable [QGVAR(varNames), createHashMap]) getOrDefault [_intel, ""]
