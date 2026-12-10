/*
* Author: Zorn
* Finds the intel as the player, like the end of the progress bar does, and waits for it. Scheduled only.
*
* Arguments:
* 0: Intel id <STRING>
*
* Return Value:
* Found within 10 s? <BOOL>
*
* Example:
* ["mum_intel_0"] call autotest_helper_fnc_intelFind
*/

params ["_id"];

["mum_intel_EH_intelFound", [_id, player]] call CBA_fnc_serverEvent;
[{ [player, _this] call mum_intel_fnc_hasBeenFoundByUnit }, 10, _id] call autotest_fnc_waitFor
