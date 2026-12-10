/*
* Author: Zorn
* Creates an intel object next to the player (shared with the finder only, object stays, 1 s action).
*
* Arguments:
* 0: Intel title <STRING>
*
* Return Value:
* [object, intel id] - the id is "" if the intel was not created <ARRAY>
*
* Example:
* ["Autotest Intel"] call autotest_helper_fnc_intelCreate
*/

params ["_title"];

private _object = createVehicle ["Land_File1_F", player getPos [3 + random 2, random 360], [], 0, "CAN_COLLIDE"];
[_object, _title, "Autotest intel content", "Autotest", false, "Gather Intel", 1, "BODY", "UNIT"] call mum_intel_fnc_createIntel;

private _catalog = missionNamespace getVariable ["mum_intel_catalog", createHashMap];
private _id = "";
{ if ((_y getVariable ["object", objNull]) isEqualTo _object) exitWith { _id = _x }; } forEach _catalog;

[_object, _id]
