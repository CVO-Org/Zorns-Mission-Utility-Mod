#include "../../script_component.hpp"

/*
* Author: Zorn
* Function to add CBA Events
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* Called via preInit
*
* Public: No
*/


// CBA Events for the cration of the Crate
[
    QGVAR(EH_ace_setDraggable),
    {
        if !(hasInterface) exitWith {};
        _this call ace_dragging_fnc_setDraggable;
    }
] call CBA_fnc_addEventHandler;

[
    QGVAR(EH_ace_setCarryable),
    {
        if !(hasInterface) exitWith {};
        _this call ace_dragging_fnc_setCarryable;
    }
] call CBA_fnc_addEventHandler;

// CBA Events for the handling of the request

[QGVAR(EH_request), FUNC(request_server)] call CBA_fnc_addEventHandler;

// Server refused (some) crates of a request, because their limit was reached
[
    QGVAR(EH_requestLimited),
    {
        params [ ["_names", [], [[]]], ["_nothingDelivered", false, [false]] ];
        if !(hasInterface) exitWith {};
        private _text = [LLSTRING(request_limitPartial), LLSTRING(request_limitRefused)] select _nothingDelivered;
        hint format [_text, _names joinString ", "];
    }
] call CBA_fnc_addEventHandler;

// CBA Events for the registration of Data

[
    QGVAR(EH_setData),
    {
        params [
            ["_dataType", nil, [""]            ],
            ["_id",       nil, [""]            ],
            ["_data",     nil, [createHashMap] ]
        ];
        missionNamespace getVariable _dataType set [_id, _data];
    }
] call CBA_fnc_addEventHandler;

[QGVAR(EH_createAccessPoint), FUNC(createAccessPoint)] call CBA_fnc_addEventHandler;
