/*
* Author: Zorn
* Returns the ACE interaction (type 0) of the given name on the object, or [] if it is not there.
*
* Arguments:
* 0: Object <OBJECT>
* 1: Action name <STRING>
*
* Return Value:
* ACE action array <ARRAY>
*
* Example:
* [_object, "mum_intel_intelAction"] call autotest_helper_fnc_intelGetAction
*/

params ["_object", "_name"];

private _list = _object getVariable ["ace_interact_menu_actions", []];
private _index = _list findIf { (_x select 0 select 0) isEqualTo _name };
if (_index == -1) then { [] } else { _list select _index select 0 }
