#include "../../script_component.hpp"

/*
* Author: Zorn
* Server-side request handler.
* Enforces crate limits, creates crate objects from classnames, updates request structure, executes delivery handling.
*
* Arguments:
* 0: _request - Request hashmap with delivery_mode, destination, crate IDs, etc. <HASHMAP>
*
* Return Value:
* nil
*
* Example:
* [requestHashMap] call mum_csc_fnc_request_server
*
* Public: No
*/

/*

private _request = createHashMapFromArray [
    [ "requester",     _display getVariable "requester" ],
    [ "target",        _display getVariable "target"    ],
    [ "crates",        _crates           ],
    [ "destination",   [0,0,0]   ],
    [ "delivery_mode", _display getVariable QGVAR(delivery_mode) ]
];
*/

params ["_request"]; // hashmap

// INFO_1(Request Recieved On Server: %1,_request);

//// Handle Crate Limits - the server is authoritative, the client side UI check is only a convenience.
// Each requested crate counts as one use. Zeus requests ignore the limits and do not count towards them.
private _isZeus = _request getOrDefault ["isZeus", false];
private _usage = missionNamespace getVariable [QGVAR(crateUsage), createHashMap];
private _added = createHashMap;
private _accepted = [];
private _refused = [];

{
    private _crateData = GVAR(crates) get _x;
    if (isNil "_crateData") then { _refused pushBack _x; continue };

    private _limit = _crateData getOrDefault ["limit", 0];
    if (_isZeus || { _limit < 1 }) then { _accepted pushBack _x; continue };

    private _count = _added getOrDefault [_x, 0];
    if ((_usage getOrDefault [_x, 0]) + _count < _limit) then {
        _added set [_x, _count + 1];
        _accepted pushBack _x;
    } else {
        _refused pushBack _x;
    };
} forEach (_request get "crates");

if (_refused isNotEqualTo []) then {
    private _names = (_refused arrayIntersect _refused) apply { GVAR(crates) getOrDefault [_x, createHashMap] getOrDefault ["displayName", _x] };
    WARNING_2("Request limited - refused crates: %1 - requester: %2",_refused,_request get "requester");
    [QGVAR(EH_requestLimited), [_names, _accepted isEqualTo []], _request get "requester"] call CBA_fnc_targetEvent;
};

if (_accepted isEqualTo []) exitWith { nil }; // Nothing left to deliver - no delivery, no cooldown

// Store and broadcast the new usage (JIP compatible)
if (count _added > 0) then {
    { _usage set [_x, (_usage getOrDefault [_x, 0]) + _y]; } forEach _added;
    missionNamespace setVariable [QGVAR(crateUsage), _usage, true];
};

//// Handle Creation of the Crates
// Array of Classnames -> Array of hashmaps -> crate objects
private _crates = _accepted apply { GVAR(crates) get _x } apply { [_x] call FUNC(createCrate) };


// Store the crates in the request hashmap
_request set ["crates", _crates];

ZRN_LOG_MSG_1(Crates created. Next: Delivery,_crates);

[_request] call FUNC(handle_delivery);

nil
