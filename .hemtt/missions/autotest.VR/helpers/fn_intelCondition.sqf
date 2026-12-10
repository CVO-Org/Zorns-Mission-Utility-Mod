/*
* Author: Zorn
* Evaluates the condition of an ACE action on the object for the player.
*
* Arguments:
* 0: Object <OBJECT>
* 1: ACE action array <ARRAY>
*
* Return Value:
* Is the action shown? <BOOL>
*
* Example:
* [_object, _action] call autotest_helper_fnc_intelCondition
*/

params ["_object", "_action"];

[_object, player, _action select 6] call (_action select 4)
