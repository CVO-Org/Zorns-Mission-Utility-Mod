/*
* Author: Zorn
* Relative positions: works on what the tool did in the editor (tests\eden_relpos.sqf).
* Attached with the exported values, everything has to be where the tool showed it.
*
* Arguments:
* None
*
* Return Value:
* Tests <ARRAY>
*
* Example:
* [["relpos"]] spawn autotest_fnc_runAll;
*
* Public: No
*/

[
    ["Class list and export in the editor", {
        private _classes = ["C_Van_01_fuel_F", "B_Truck_01_fuel_F", "Land_TTowerBig_2_F"];
        ["list read, unknown class left out", uiNamespace getVariable "relpos_classes", _classes] call autotest_fnc_checkEqual;
        ["all classes saved", uiNamespace getVariable "relpos_saved", _classes] call autotest_fnc_checkEqual;
        (uiNamespace getVariable "relpos_search") params ["_found", "_time"];
        ["search finds something", _found > 0, [_found, _time]] call autotest_fnc_check;

        private _all = uiNamespace getVariable "relpos_all";
        { diag_log text ("[ RELPOS ] " + _x) } forEach (_all splitString endl);
        ["every class in the export", _classes findIf { !(("class " + _x + ": ") in _all) }, -1] call autotest_fnc_checkEqual;

        private _inherit = uiNamespace getVariable "relpos_inherit";
        { diag_log text ("[ RELPOS ] " + _x) } forEach (_inherit splitString endl);
        ["no minus zero", "-0.000" in _inherit, false] call autotest_fnc_checkEqual;
    }],

    ["Clicks hit what is under the cursor", {
        {
            _x params ["_class", "", "_hit", "_screen", "_clicked"];
            [_class + " hit", _hit, _screen] call autotest_fnc_check;
            if (_hit) then {
                private _error = _screen distance2D _clicked;
                [_class + " position is where the click was", _error < 0.005, [_screen, _clicked]] call autotest_fnc_check;
            };
        } forEach (uiNamespace getVariable ["relpos_records", []]);
    }],

    ["Exported values land in the same place", {
        {
            _x params ["_class", "_objectClass", "", "", "", "_helpers", "_texts"];
            private _isObject = _objectClass isNotEqualTo "";
            { diag_log text format ["[ RELPOS ] %1", _x] } forEach ((_texts joinString endl) splitString endl);

            // a tilted target. Vehicles would fall, so they are frozen until the rotation is read
            private _target = createVehicle [_class, [0, 0, 0], [], 0, "CAN_COLLIDE"];
            if (_target isKindOf "LandVehicle") then { _target enableSimulation false };
            _target setVectorDirAndUp ([10, 15, 40] call mum_relpos_fnc_getVectors);
            _target setPosWorld [3000, 3000, 100];

            private _exported = (parseSimpleArray (_texts select 2)) select 0 select 1;
            {
                _x params ["_type", "_position", "_dir", "_up"];
                private _values = _exported select _forEachIndex;
                private _offset = [_values, _values select 0] select _isObject;

                private _object = createVehicle [_type, [0, 0, 0], [], 0, "CAN_COLLIDE"];
                _object attachTo [_target, _offset];
                if (_isObject) then { _object setVectorDirAndUp [_values select 1, _values select 2] };

                private _error = (_target vectorWorldToModel (getPosWorld _object vectorDiff (_target modelToWorldWorld [0, 0, 0]))) distance _position;
                [format ["%1 position %2 within 3 mm", _class, _forEachIndex + 1], _error < 0.003, _error] call autotest_fnc_check;

                if (_isObject) then {
                    _target enableSimulation true;
                    uiSleep 0.5;
                    private _turn = ((_target vectorWorldToModel vectorDir _object) distance _dir) max ((_target vectorWorldToModel vectorUp _object) distance _up);
                    [format ["%1 rotation %2", _class, _forEachIndex + 1], _turn < 0.005, _turn] call autotest_fnc_check;
                    _target enableSimulation false;
                };
                deleteVehicle _object;
            } forEach _helpers;
            deleteVehicle _target;
        } forEach (uiNamespace getVariable ["relpos_records", []]);
    }],

    ["Axes can be dragged", {
        {
            _x params ["_axis", "_held", "_moved"];
            private _expected = [[0.3, 0, 0], [0, 0.3, 0], [0, 0, 0.3]] select _forEachIndex;
            [format ["axis %1 found and held", _forEachIndex], [_axis, _held], [_forEachIndex, true]] call autotest_fnc_checkEqual;
            [format ["axis %1 moved by 0.3 m", _forEachIndex], _moved distance _expected < 0.005, _moved] call autotest_fnc_check;
        } forEach (uiNamespace getVariable ["relpos_drags", []]);
    }],

    ["Positions per model", {
        (uiNamespace getVariable "relpos_model") params ["_list", "_keys", "_seen", "_next", "_sqf", "_export", "_users", "_all"];
        { diag_log text ("[ RELPOS ] " + _x) } forEach (_export splitString endl);
        { diag_log text ("[ RELPOS ] " + _x) } forEach (_sqf splitString endl);
        ["classes and models read", count _list, 4, _list] call autotest_fnc_checkEqual;
        ["same model, same positions", _keys select 0, _keys select 1] call autotest_fnc_checkEqual;
        ["shown with the right model", _seen apply { _x select 1 }, _keys] call autotest_fnc_checkEqual;
        ["tower shown with a class, tree without", (_seen select 2 select 0) isNotEqualTo "" && { (_seen select 3 select 0) isEqualTo "" }, _seen] call autotest_fnc_check;
        ["the class passes its positions on to the model", _seen select 0 select 2, 2] call autotest_fnc_checkEqual;
        ["save does both vans", _next, 2] call autotest_fnc_checkEqual;
        ["each model once in the SQF", count parseSimpleArray _sqf, 3] call autotest_fnc_checkEqual;

        // going up from each class with the model, an exported one comes before any other model
        private _uncovered = _all select {
            private _config = configFile >> "CfgVehicles" >> _x;
            while { !isNull _config && { !(configName _config in _users) } } do { _config = inheritsFrom _config };
            isNull _config
        };
        [format ["%1 classes covered by %2", count _all, count _users], _uncovered, []] call autotest_fnc_checkEqual;
        ["every one of them in the export", _users findIf { !(("class " + _x + ": ") in _export) }, -1] call autotest_fnc_checkEqual;
    }],

    ["Eden selection goes into the list", {
        [
            "first new class shown, each once", uiNamespace getVariable "relpos_selection",
            [["C_Hatchback_01_F"], 0, ["C_Hatchback_01_F", "C_SUV_01_F"], 1, "C_SUV_01_F"]
        ] call autotest_fnc_checkEqual;
    }],

    ["Rings turn the object", {
        private _expected = [[45, 30, 170], [20, 55, 170], [20, 30, -165], [20, 30, -165]];
        {
            _x params ["_ring", "_elevation", "_held", "_rotation"];
            private _error = _rotation distance (_expected select _forEachIndex);
            [format ["ring %1, camera at %2 degrees", _ring, _elevation], _held && { _error < 1.1 }, [_held, _rotation]] call autotest_fnc_check;
        } forEach (uiNamespace getVariable ["relpos_turns", []]);
    }]
]
