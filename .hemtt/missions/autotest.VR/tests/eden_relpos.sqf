// Runs in the editor, before the preview (called by init3DEN.sqf): works through a class list with the tool
// and keeps what it exported for the suite fn_relpos.sqf, which attaches everything again in the preview.

disableSerialization;
private _records = [];
private _fnc_shot = {
    // a script outside the game takes the picture when it sees the line
    uiSleep 1;
    diag_log text format ["[ RELPOS ] shot %1", _this];
    uiSleep 2;
};

// what is selected in Eden goes into the list, also when the list is not empty
private _entities = ["C_Hatchback_01_F", "C_Hatchback_01_F", "C_SUV_01_F"] apply { create3DENEntity ["Object", _x, [20 + 10 * random 5, 20, 0]] };
set3DENSelected (_entities select [0, 2]);
call mum_relpos_fnc_open;
uiSleep 1;
private _session = mum_relpos_session;
private _selection = [+(_session get "classes"), _session get "index"];
(uiNamespace getVariable "mum_relpos_display") closeDisplay 2;
uiSleep 1;
set3DENSelected _entities;
call mum_relpos_fnc_open;
uiSleep 1;
_selection append [+(_session get "classes"), _session get "index", typeOf mum_relpos_target];
uiNamespace setVariable ["relpos_selection", _selection];
delete3DENEntities _entities;
(_session get "classes") resize 0;
[0] call mum_relpos_fnc_showClass;

// a list as it is copied from a script, with a class that doesn't exist and a wrong case
["[""C_Van_01_fuel_F"", ""b_truck_01_fuel_f"",
Land_TTowerBig_2_F; no_such_class_F]"] call mum_relpos_fnc_addClasses;
uiNamespace setVariable ["relpos_classes", +(_session get "classes")];

private _objects = ["", "Land_CampingChair_V1_F", ""];
{
    private _class = _x;
    _session set ["object", _objects select _forEachIndex];
    [_forEachIndex] call mum_relpos_fnc_showClass;
    uiSleep 1;

    // click a bit beside the middle of the view, the tower is a lattice: try some spots
    private _screen = [0.5, 0.5];
    private _hit = false;
    {
        _screen = _x;
        _hit = [_screen] call mum_relpos_fnc_placeAt;
        if (_hit) exitWith {};
    } forEach [[0.52, 0.53], [0.5, 0.5], [0.49, 0.6], [0.505, 0.7], [0.5, 0.8]];

    private _clicked = [];
    if (_hit) then { _clicked = worldToScreen ASLToAGL getPosWorld (mum_relpos_helpers select 0) };

    // second position: moved by buttons and typed values
    mum_relpos_active = 1;
    private _hit2 = [_screen] call mum_relpos_fnc_placeAt;
    [0, 0.5] call mum_relpos_fnc_change;
    [2, 1.234, true] call mum_relpos_fnc_change;
    [3, 20] call mum_relpos_fnc_change;
    [4, 30] call mum_relpos_fnc_change;
    [5, 70, true] call mum_relpos_fnc_change;

    private _texts = [0, 1, 2, 3] apply {
        _session set ["format", _x];
        [[_class]] call mum_relpos_fnc_format
    };
    _session set ["format", 0];
    call mum_relpos_fnc_refresh;

    _records pushBack [
        _class, _session get "object", _hit && _hit2, _screen, _clicked,
        mum_relpos_helpers apply { [typeOf _x, getPosWorld _x vectorDiff (mum_relpos_target modelToWorldWorld [0, 0, 0]), vectorDir _x, vectorUp _x] },
        _texts
    ];
    _class call _fnc_shot;

    // not after the last one: that would copy to the clipboard of the user
    if (_forEachIndex < 2) then { call mum_relpos_fnc_saveNext } else { (_session get "saved") pushBack _class };
} forEach +(_session get "classes");

uiNamespace setVariable ["relpos_saved", +(_session get "saved")];
_session set ["object", ""];
uiNamespace setVariable ["relpos_all", [_session get "saved"] call mum_relpos_fnc_format];

// parent and child in one list: the parent comes first and is not declared again
(_session get "points") set ["C_Van_01_transport_F", [[[1, 2, -0.0001], [0, 0, 0]]]];
(_session get "points") set ["C_Van_01_transport_white_F", [[[3, 4, 5], [0, 0, 0]]]];
uiNamespace setVariable ["relpos_inherit", [["C_Van_01_transport_white_F", "C_Van_01_transport_F"]] call mum_relpos_fnc_format];

// every axis: hold it in its middle, pull it 0.3 m further
[0] call mum_relpos_fnc_showClass;
uiSleep 1;
mum_relpos_active = 1;
call mum_relpos_fnc_refresh;
private _axes = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
private _length = (mum_relpos_view select 0) * 0.12;
private _drags = [];
{
    private _before = +((call mum_relpos_fnc_getPoints) select 1 select 0);
    private _fnc_screen = { worldToScreen ASLToAGL (mum_relpos_target modelToWorldWorld (_before vectorAdd (_x vectorMultiply _this))) };
    private _from = (_length * 0.6) call _fnc_screen;
    private _to = (_length * 0.6 + 0.3) call _fnc_screen;
    private _axis = [_from] call mum_relpos_fnc_getHandleAt;
    private _held = [_from] call mum_relpos_fnc_dragStart;
    if (_held) then { [_to] call mum_relpos_fnc_dragMove };
    private _after = +((call mum_relpos_fnc_getPoints) select 1 select 0);
    if (_forEachIndex isEqualTo 2) then { "drag" call _fnc_shot };
    mum_relpos_handleDrag = [];
    _drags pushBack [_axis, _held, _after vectorDiff _before];
} forEach _axes;
uiNamespace setVariable ["relpos_drags", _drags];

// every ring of an object: turn it by 25 degrees. The last one again, seen from the side
_session set ["object", "Land_CampingChair_V1_F"];
[1] call mum_relpos_fnc_showClass;
mum_relpos_active = 1;
call mum_relpos_fnc_refresh;
private _turns = [];
{
    _x params ["_ring", "_elevation"];
    mum_relpos_view set [2, _elevation];
    call mum_relpos_fnc_updateCamera;
    uiSleep 0.5;
    private _point = (call mum_relpos_fnc_getPoints) select 1;
    _point set [1, [20, 30, 170]];
    call mum_relpos_fnc_refresh;
    ([_ring, _point select 1] call mum_relpos_fnc_getRing) params ["", "_zero", "_quarter"];
    private _radius = (mum_relpos_view select 0) * 0.16;
    private _fnc_onRing = {
        mum_relpos_target modelToWorldWorld ((_point select 0) vectorAdd (_zero vectorMultiply (_radius * cos _this)) vectorAdd (_quarter vectorMultiply (_radius * sin _this)))
    };
    // from the side that faces the camera, where no other handle is in front
    private _angles = [];
    for "_angle" from 0 to 355 step 5 do { _angles pushBack [getPosASL mum_relpos_camera vectorDistance ((_angle + 12) call _fnc_onRing), _angle] };
    _angles sort true;
    private _found = _angles findIf { ([worldToScreen ASLToAGL ((_x select 1) call _fnc_onRing)] call mum_relpos_fnc_getHandleAt) isEqualTo _ring };
    private _held = false;
    if (_found >= 0) then {
        private _angle = _angles select _found select 1;
        _held = [worldToScreen ASLToAGL (_angle call _fnc_onRing)] call mum_relpos_fnc_dragStart;
        private _to = worldToScreen ASLToAGL ((_angle + 25) call _fnc_onRing);
        if (_held) then { [_to] call mum_relpos_fnc_dragMove };
    };
    _turns pushBack [_ring, _elevation, _held, +(_point select 1)];
    if (_forEachIndex isEqualTo 2) then { "ring" call _fnc_shot };
    mum_relpos_handleDrag = [];
} forEach [[3, 20], [4, 20], [5, 20], [5, 0]];
uiNamespace setVariable ["relpos_turns", _turns];
_session set ["object", ""];

// per model: two classes with the same one, the path of a model with classes and of one without
private _tree = "a3\plants_f\tree\t_populusn3s_f.p3d";
(_session get "classes") resize 0;
["C_Van_01_fuel_F I_G_Van_01_fuel_F \A3\Structures_F\Ind\Transmitter_Tower\TTowerBig_2_F.p3d " + _tree] call mum_relpos_fnc_addClasses;
private _list = +(_session get "classes");
_session set ["mode", 1];
_session set ["saved", []];
private _keys = _list apply { [_x] call mum_relpos_fnc_getKey };
private _seen = [];
{
    [_forEachIndex] call mum_relpos_fnc_showClass;
    uiSleep 1;
    _seen pushBack [typeOf mum_relpos_target, toLower (getModelInfo mum_relpos_target select 1), count (call mum_relpos_fnc_getPoints)];
    (_session get "points") set [_keys select _forEachIndex, [[[1, 2, 3 + _forEachIndex], [0, 0, 0]]]];
} forEach _list;
"model_tree" call _fnc_shot;
[0] call mum_relpos_fnc_showClass;
call mum_relpos_fnc_saveNext;
private _next = _session get "index";
_session set ["format", 2];
private _sqf = [_list] call mum_relpos_fnc_format;
_session set ["format", 0];
private _export = [_list] call mum_relpos_fnc_format;
[0] call mum_relpos_fnc_showClass;
"model_van" call _fnc_shot;
private _users = [_keys select 0, "ace_refuel_hooks"] call mum_relpos_fnc_getModelClasses;
uiNamespace setVariable ["relpos_model", [_list, _keys, _seen, _next, _sqf, _export, _users, (call mum_relpos_fnc_getModels) get (_keys select 0)]];
_session set ["mode", 0];

private _search = (uiNamespace getVariable "mum_relpos_display") displayCtrl 1001;
_search ctrlSetText "fuel truck";
private _time = diag_tickTime;
call mum_relpos_fnc_search;
uiNamespace setVariable ["relpos_search", [lbSize ((uiNamespace getVariable "mum_relpos_display") displayCtrl 1002), diag_tickTime - _time]];
"search" call _fnc_shot;

(uiNamespace getVariable "mum_relpos_display") closeDisplay 2;
"editor" call _fnc_shot;
uiNamespace setVariable ["relpos_records", _records];
