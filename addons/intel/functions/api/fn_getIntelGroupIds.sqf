#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Returns the intel ids of every intel item in an intel group.
* Combine with MUM_intel_fnc_isIntelFound or MUM_intel_fnc_getIntelFinders to check single items of a group.
*
* Locality: Any machine. Reads public data set by the server - on clients, it can lag behind the server for a moment.
*
* Arguments:
* 0: _intelGroup    <STRING>
*           Name of the intel group, as set in the module or MUM_intel_fnc_createIntel. Case sensitive.
*
* Return Value:
* Intel IDs, sorted in the order they were created, empty for an unknown group or "" <ARRAY of STRINGs>
*
* Example:
* ["Bomb Makers Hideout"] call MUM_intel_fnc_getIntelGroupIds;
*
* Public: Yes
*/

params [ ["_intelGroup", "", [""]] ];

// Intel without a group name is not a group
if (_intelGroup isEqualTo "") exitWith { [] };

private _catalog = [QGVAR(catalog)] call EFUNC(catalog,getCatalog);

private _ids = [];
{
    if ((_y getVariable ["intelGroup", ""]) isEqualTo _intelGroup) then { _ids pushBack _x; };
} forEach _catalog;

// Hashmap order is random - sort by the number of the id ("mum_intel_12" -> 12)
private _sortable = _ids apply { [parseNumber ((_x splitString "_") select -1), _x] };
_sortable sort true;

_sortable apply { _x select 1 }
