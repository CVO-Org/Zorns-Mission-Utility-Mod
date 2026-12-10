#include "../../script_component.hpp"

/*
* Author: Zorn, based on the intel action of Zeus Enhanced by mharis001
* Adds the ACE intel actions to the given object:
* - the "gather intel" action for players the intel has not been shared with yet
* - a no-op "Intel already collected" action for players who already have the intel, so the object does not look broken
*
* Arguments:
* 0: Intel object <OBJECT>
* 1: Intel ID <STRING>
*
* Return Value:
* None
*
* Example:
* [_object, "mum_intel_0"] call mum_intel_fnc_addIntelAction
*
* Public: No
*/

#define INTEL_ACTION_ICON "\a3\ui_f\data\igui\cfg\simpletasks\types\documents_ca.paa"

params ["_object", "_id"];

private _intelData = missionNamespace getVariable _id;

private _actionTitle    = _intelData getVariable "actionTitle";
private _actionSound    = _intelData getVariable "actionSound";
private _actionDuration = _intelData getVariable "actionDuration";

private _action = [
    QGVAR(intelAction),
    _actionTitle,
    INTEL_ACTION_ICON,
    FUNC(action_statement),
    {
        params ["", "_player", "_args"];
        !([_player, _args select 0] call FUNC(hasBeenFoundByUnit))
    },
    {},
    [_id, _actionTitle, _actionSound, _actionDuration]
] call ace_interact_menu_fnc_createAction;

[_object, 0, ["ACE_MainActions"], _action] call ace_interact_menu_fnc_addActionToObject;


// Feedback action for players who already have this intel - see #120
private _actionCollected = [
    QGVAR(intelActionCollected),
    LLSTRING(IntelAlreadyCollected),
    INTEL_ACTION_ICON,
    {
        params ["", "", "_args"];
        if (SET(openMapOnCollected)) exitWith { [_args select 0] call FUNC(showIntelOnMap); };

        private _intelTitle = (missionNamespace getVariable (_args select 0)) getVariable "intelTitle";
        [
            [INTEL_ACTION_ICON, 1.25],
            [format [LLSTRING(IntelAlreadyCollected_Hint), _intelTitle]],
            false
        ] call CBA_fnc_notify;
    },
    {
        params ["", "_player", "_args"];
        [_player, _args select 0] call FUNC(hasBeenFoundByUnit)
    },
    {},
    [_id]
] call ace_interact_menu_fnc_createAction;

[_object, 0, ["ACE_MainActions"], _actionCollected] call ace_interact_menu_fnc_addActionToObject;
