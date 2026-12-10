#include "../../script_component.hpp"

/*
* Author: Zorn
* Opens the map of the local player with the diary record of the given intel selected.
* Writes the diary record first if the player does not have it (for example after respawn).
*
* Arguments:
* 0: Intel ID <STRING>
*
* Return Value:
* None
*
* Example:
* ["mum_intel_0"] call mum_intel_fnc_showIntelOnMap
*
* Public: No
*/

params [ ["_id", "", [""]] ];

if (!hasInterface || { _id isEqualTo "" }) exitWith {};

private _intelData = missionNamespace getVariable [_id, objNull];
if (isNull _intelData) exitWith {};

private _intelTitle = _intelData getVariable "intelTitle";

private _fnc_findRecord = {
    private _allRecords = player allDiaryRecords QGVAR(subject);
    private _index = _allRecords findIf { _x select 1 isEqualTo _intelTitle };
    if (_index == -1) then { -1 } else { _allRecords select _index select 0 }
};

private _recordIndex = call _fnc_findRecord;
if (_recordIndex == -1) then {
    [_id] call FUNC(writeIntelDiary);
    _recordIndex = call _fnc_findRecord;
};

private _diaryLink = if (_recordIndex == -1) then { QGVAR(subject) } else { format ["%1:Record%2", QGVAR(subject), _recordIndex] };

openMap [true, false];

// The diary can only be switched once the map is open
[
    { visibleMap },
    { player selectDiarySubject _this; },
    _diaryLink,
    5
] call CBA_fnc_waitUntilAndExecute;
