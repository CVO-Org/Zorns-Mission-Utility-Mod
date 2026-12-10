#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Returns how many more of a limited crate can be requested in this mission.
* The usage is counted by the server and broadcast to all clients (JIP compatible), so this works on every machine.
*
* Arguments:
* 0: _crateID - Crate ID <STRING>
*
* Return Value:
* Remaining amount, or -1 when the crate is unlimited or unknown <NUMBER>
*
* Example:
* ["my_ammo_crate"] call mum_csc_fnc_getCrateRemaining
*
* Public: Yes
*/

params [ ["_crateID", "", [""]] ];

private _crateData = GVAR(crates) getOrDefault [toLowerANSI _crateID, createHashMap];
private _limit = _crateData getOrDefault ["limit", 0];

if (_limit < 1) exitWith { -1 };

private _used = (missionNamespace getVariable [QGVAR(crateUsage), createHashMap]) getOrDefault [toLowerANSI _crateID, 0];

(_limit - _used) max 0 // return
