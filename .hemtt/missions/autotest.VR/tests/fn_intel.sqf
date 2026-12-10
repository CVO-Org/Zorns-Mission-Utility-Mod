/*
* Author: Zorn
* Intel suite: the ACE intel actions of an intel object before and after the player found it,
* the "Intel already collected" action (#120) and opening the map with the intel selected (CBA settings).
*
* The two map settings are switched through their global variables and restored after each test,
* so the player's CBA settings profile stays untouched.
*
* Arguments:
* None
*
* Return Value:
* Tests <ARRAY>
*
* Example:
* [["intel"]] spawn autotest_fnc_runAll;
*
* Public: No
*/

#define ACTION_GATHER "mum_intel_intelAction"
#define ACTION_COLLECTED "mum_intel_intelActionCollected"
#define SET_ON_COLLECTED "mum_intel_set_openMapOnCollected"
#define SET_ON_FOUND "mum_intel_set_openMapOnFound"

// Helpers: helpers\fn_intel*.sqf and fn_closeMap.sqf (autotest_helper_fnc_*)

[
    ["Functions and settings", {
        params ["_ctx"];
        {
            [_x + " compiled", !isNil _x && { (missionNamespace getVariable _x) isEqualType {} }] call autotest_fnc_check;
        } forEach ["mum_intel_fnc_createIntel", "mum_intel_fnc_addIntelAction", "mum_intel_fnc_showIntelOnMap", "mum_intel_fnc_hasBeenFoundByUnit"];

        private _ready = [{ missionNamespace getVariable ["cba_settings_ready", false] }, 10] call autotest_fnc_waitFor;
        ["CBA settings ready", _ready] call autotest_fnc_check;

        ["openMapOnCollected defaults to on", [SET_ON_COLLECTED, "default"] call CBA_settings_fnc_get, true] call autotest_fnc_checkEqual;
        ["openMapOnFound defaults to on", [SET_ON_FOUND, "default"] call CBA_settings_fnc_get, true] call autotest_fnc_checkEqual;
    }, 30],

    ["New intel shows only the gather action", {
        params ["_ctx"];
        (["Autotest Intel A"] call autotest_helper_fnc_intelCreate) params ["_object", "_id"];
        _ctx set ["objects", [_object]];
        _ctx set ["a", [_object, _id]];
        ["intel created and in the catalog", _id isNotEqualTo "", _id] call autotest_fnc_check;

        private _added = [{ ([_object, ACTION_COLLECTED] call autotest_helper_fnc_intelGetAction) isNotEqualTo [] }, 10] call autotest_fnc_waitFor;
        ["both actions added to the object", _added && { ([_object, ACTION_GATHER] call autotest_helper_fnc_intelGetAction) isNotEqualTo [] }] call autotest_fnc_check;
        if (!_added) exitWith {};

        ["gather action shown", [_object, [_object, ACTION_GATHER] call autotest_helper_fnc_intelGetAction] call autotest_helper_fnc_intelCondition, true] call autotest_fnc_checkEqual;
        ["collected action hidden", [_object, [_object, ACTION_COLLECTED] call autotest_helper_fnc_intelGetAction] call autotest_helper_fnc_intelCondition, false] call autotest_fnc_checkEqual;
    }, 30],

    ["Found intel: collected action instead of nothing (#120), map opens (openMapOnFound on)", {
        params ["_ctx"];
        if !("a" in _ctx) exitWith { ["no intel from the previous test"] call autotest_fnc_skip };
        (_ctx get "a") params ["_object", "_id"];

        private _old = missionNamespace getVariable [SET_ON_FOUND, true];
        missionNamespace setVariable [SET_ON_FOUND, true];

        ["found by the player", [_id] call autotest_helper_fnc_intelFind] call autotest_fnc_check;
        ["map opened", [{ visibleMap }, 5] call autotest_fnc_waitFor] call autotest_fnc_check;
        call autotest_helper_fnc_closeMap;

        ["gather action removed", [_object, ACTION_GATHER] call autotest_helper_fnc_intelGetAction, []] call autotest_fnc_checkEqual;
        private _collected = [_object, ACTION_COLLECTED] call autotest_helper_fnc_intelGetAction;
        ["collected action still on the object", _collected isNotEqualTo []] call autotest_fnc_check;
        if (_collected isNotEqualTo []) then {
            ["collected action shown", [_object, _collected] call autotest_helper_fnc_intelCondition, true] call autotest_fnc_checkEqual;
        };

        private _records = player allDiaryRecords "mum_intel_subject";
        ["diary record written", _records findIf { _x select 1 isEqualTo "Autotest Intel A" } != -1] call autotest_fnc_check;

        missionNamespace setVariable [SET_ON_FOUND, _old];
    }, 60],

    ["Found intel, openMapOnFound off: map stays closed", {
        params ["_ctx"];
        (["Autotest Intel B"] call autotest_helper_fnc_intelCreate) params ["_object", "_id"];
        (_ctx get "objects") pushBack _object;

        private _old = missionNamespace getVariable [SET_ON_FOUND, true];
        missionNamespace setVariable [SET_ON_FOUND, false];

        ["found by the player", [_id] call autotest_helper_fnc_intelFind] call autotest_fnc_check;
        uiSleep 1;
        ["map not opened", visibleMap, false] call autotest_fnc_checkEqual;
        if (visibleMap) then { call autotest_helper_fnc_closeMap; };

        missionNamespace setVariable [SET_ON_FOUND, _old];
    }, 30],

    ["Collected action opens the map (openMapOnCollected on) or only notifies (off)", {
        params ["_ctx"];
        if !("a" in _ctx) exitWith { ["no intel from the previous tests"] call autotest_fnc_skip };
        (_ctx get "a") params ["_object"];
        private _action = [_object, ACTION_COLLECTED] call autotest_helper_fnc_intelGetAction;
        if (_action isEqualTo []) exitWith { ["collected action missing", false] call autotest_fnc_check };

        private _old = missionNamespace getVariable [SET_ON_COLLECTED, true];

        missionNamespace setVariable [SET_ON_COLLECTED, true];
        [_object, player, _action select 6] call (_action select 3);
        ["on: map opened", [{ visibleMap }, 5] call autotest_fnc_waitFor] call autotest_fnc_check;
        call autotest_helper_fnc_closeMap;

        missionNamespace setVariable [SET_ON_COLLECTED, false];
        [_object, player, _action select 6] call (_action select 3);
        uiSleep 1;
        ["off: map not opened", visibleMap, false] call autotest_fnc_checkEqual;
        if (visibleMap) then { call autotest_helper_fnc_closeMap; };

        missionNamespace setVariable [SET_ON_COLLECTED, _old];
    }, 30],

    ["showIntelOnMap writes a missing diary record", {
        params ["_ctx"];
        if !("a" in _ctx) exitWith { ["no intel from the previous tests"] call autotest_fnc_skip };
        (_ctx get "a") params ["", "_id"];

        // A respawned unit has no diary records: remove the record and ask for the map again
        private _records = player allDiaryRecords "mum_intel_subject";
        { player removeDiaryRecord ["mum_intel_subject", _x select 8]; } forEach (_records select { _x select 1 isEqualTo "Autotest Intel A" });

        [_id] call mum_intel_fnc_showIntelOnMap;
        ["map opened", [{ visibleMap }, 5] call autotest_fnc_waitFor] call autotest_fnc_check;
        _records = player allDiaryRecords "mum_intel_subject";
        ["diary record written again", _records findIf { _x select 1 isEqualTo "Autotest Intel A" } != -1] call autotest_fnc_check;
        call autotest_helper_fnc_closeMap;

        { deleteVehicle _x } forEach (_ctx getOrDefault ["objects", []]);
    }, 30]
]
