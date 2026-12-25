#include "../../script_component.hpp"

/*
* Author: Zorn
* PreInit function - registers the CBA event handlers of the intel component.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_intel_fnc_init
*
* Public: No
*/

[ QGVAR(EH_addIntelAction), FUNC(addIntelAction) ] call CBA_fnc_addEventHandler;
[ QGVAR(EH_intelFound),     FUNC(intelFound)     ] call CBA_fnc_addEventHandler;
[ QGVAR(EH_publishIntel),   FUNC(publishIntel)   ] call CBA_fnc_addEventHandler;

// A player who leaves the game while examining something can't close it any more
if (isServer) then {
    addMissionEventHandler ["HandleDisconnect", {
        params ["_unit"];
        {
            private _object = _y getVariable ["object", objNull];
            if (_unit in (_object getVariable [QGVAR(examiners), []])) then { [_object, _unit, "stop"] call FUNC(action_animate); };
        } forEach (missionNamespace getVariable [QGVAR(catalog), createHashMap]);
        false
    }];
};

