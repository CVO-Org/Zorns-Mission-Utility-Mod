#include "..\script_component.hpp"

/*
* Author: Zorn
* Sets up the scene, the camera and the controls of the tool.
*
* Arguments:
* 0: Display <DISPLAY>
*
* Return Value:
* None
*
* Example:
* _this call mum_relpos_fnc_onLoad
*
* Public: No
*/

params ["_display"];

uiNamespace setVariable [QGVAR(display), _display]; // displays are not allowed in the mission namespace
GVAR(target) = objNull;
GVAR(helpers) = [];
GVAR(active) = 0;
GVAR(view) = [10, 150, 20, [0, 0, 0]]; // distance, bearing, elevation, focus in the space of the target
GVAR(drag) = [];
GVAR(handleDrag) = [];

// in the air, away from everything in the mission
private _middle = [worldSize / 2, worldSize / 2];
GVAR(scene) = _middle + [(getTerrainHeightASL _middle max 0) + 300];

GVAR(light) = objNull;
if (sunOrMoon < 1) then {
    GVAR(light) = "#lightpoint" createVehicleLocal [0, 0, 0];
    GVAR(light) setPosASL (GVAR(scene) vectorAdd [0, 0, 30]);
    GVAR(light) setLightBrightness 1;
    GVAR(light) setLightAmbient [1, 1, 1];
    GVAR(light) setLightColor [0, 0, 0];
};

if (is3DEN) then {
    GVAR(visionMode) = -2 call BIS_fnc_3DENVisionMode;
    ["ShowInterface", false] spawn BIS_fnc_3DENInterface;
    if (get3DENActionState "toggleMap" > 0) then { do3DENAction "toggleMap" };
};

GVAR(camera) = "camera" camCreate ASLToAGL GVAR(scene);
GVAR(camera) cameraEffect ["internal", "back"];
GVAR(camera) camPrepareFocus [-1, -1];
GVAR(camera) camPrepareFov 0.7;
GVAR(camera) camCommitPrepared 0;
showCinemaBorder false;
{
    private _label = _display ctrlCreate ["ctrlStatic", IDC_AXIS + _forEachIndex];
    _label ctrlSetText _x;
    _label ctrlSetPosition [0, 0, 10 * GRID_X, 5 * GRID_Y];
    _label ctrlSetTextColor ([[1, 0.3, 0.3, 1], [0.3, 1, 0.3, 1], [0.4, 0.6, 1, 1]] select _forEachIndex);
    _label ctrlShow false;
    _label ctrlCommit 0;
} forEach ["+X", "+Y", "+Z"];
GVAR(drawHandler) = addMissionEventHandler ["Draw3D", { call FUNC(draw) }];

// mouse
{
    _display displayAddEventHandler [_x, format ["[""%1"", _this] call %2", _x, QFUNC(onMouse)]];
} forEach ["MouseButtonDown", "MouseButtonUp", "MouseMoving", "MouseZChanged"];

// left panel
(_display displayCtrl IDC_SEARCH) ctrlAddEventHandler ["KeyUp", { call FUNC(search) }];
private _fnc_addResult = {
    private _list = TOOL_DISPLAY displayCtrl IDC_RESULTS;
    if (lbCurSel _list >= 0) then { [_list lbData lbCurSel _list] call FUNC(addClasses) };
};
(_display displayCtrl IDC_RESULTS) ctrlAddEventHandler ["LBDblClick", _fnc_addResult];
(_display displayCtrl IDC_ADD) ctrlAddEventHandler ["ButtonClick", _fnc_addResult];
(_display displayCtrl IDC_PASTE) ctrlAddEventHandler ["ButtonClick", { [copyFromClipboard] call FUNC(addClasses) }];
(_display displayCtrl IDC_CLASSES) ctrlAddEventHandler ["LBSelChanged", {
    params ["", "_index"];
    if (_index >= 0 && { _index isNotEqualTo (GVAR(session) get "index") }) then { [_index] call FUNC(showClass) };
}];
(_display displayCtrl IDC_REMOVE) ctrlAddEventHandler ["ButtonClick", {
    private _index = GVAR(session) get "index";
    private _classes = GVAR(session) get "classes";
    if (_index < count _classes) then { _classes deleteAt _index };
    [_index min (count _classes - 1) max 0] call FUNC(showClass);
}];
// the positions stay: they are back when a class is added again
(_display displayCtrl IDC_CLEAR) ctrlAddEventHandler ["ButtonClick", {
    GVAR(session) set ["classes", []];
    GVAR(session) set ["saved", []];
    [0] call FUNC(showClass);
}];

// right panel
private _entry = _display displayCtrl IDC_ENTRY;
_entry ctrlSetText (GVAR(session) get "entry");
_entry ctrlAddEventHandler ["KeyUp", {
    params ["_control"];
    GVAR(session) set ["entry", ctrlText _control];
    call FUNC(refresh);
}];

private _object = _display displayCtrl IDC_OBJECT;
_object ctrlSetText (GVAR(session) get "object");
_object ctrlAddEventHandler ["KeyUp", {
    params ["_control"];
    private _class = ctrlText _control;
    private _config = configFile >> "CfgVehicles" >> _class;
    private _valid = _class isEqualTo "" || { isClass _config };
    _control ctrlSetTextColor ([[1, 0.3, 0.3, 1], [1, 1, 1, 1]] select _valid);
    if (!_valid) exitWith {};
    if (_class isNotEqualTo "") then { _class = configName _config };
    GVAR(session) set ["object", _class];
    call FUNC(refresh);
}];

(_display displayCtrl IDC_POINTS) ctrlAddEventHandler ["LBSelChanged", {
    params ["", "_index"];
    if (_index < 0 || { _index isEqualTo GVAR(active) }) exitWith {};
    GVAR(active) = _index;
    call FUNC(refresh);
}];
// an index after the last position: the next click adds it
(_display displayCtrl IDC_NEWPOINT) ctrlAddEventHandler ["ButtonClick", {
    GVAR(active) = count (call FUNC(getPoints));
    call FUNC(refresh);
    (TOOL_DISPLAY displayCtrl IDC_STATUS) ctrlSetText LLSTRING(nextClick);
}];
(_display displayCtrl IDC_DELPOINT) ctrlAddEventHandler ["ButtonClick", {
    private _points = call FUNC(getPoints);
    if (GVAR(active) < count _points) then { _points deleteAt GVAR(active) };
    GVAR(active) = GVAR(active) min (count _points - 1) max 0;
    call FUNC(refresh);
}];

{
    _x params ["_idc", "_key", "_items"];
    private _combo = _display displayCtrl _idc;
    {
        _x params ["_text", "_value"];
        _combo lbSetValue [_combo lbAdd _text, _value];
    } forEach _items;
    _combo lbSetCurSel (GVAR(session) get _key);
    _combo setVariable [QGVAR(key), _key];
    _combo ctrlAddEventHandler ["LBSelChanged", {
        params ["_control", "_index"];
        private _key = _control getVariable QGVAR(key);
        GVAR(session) set [_key, _index];
        if (_key isEqualTo "mode") then { GVAR(active) = 0 };
        call FUNC(refresh);
    }];
} forEach [
    // in mm and degrees, lbValue takes whole numbers only
    [IDC_STEP, "step", [["1 mm", 1], ["5 mm", 5], ["1 cm", 10], ["5 cm", 50], ["10 cm", 100], ["50 cm", 500]]],
    [IDC_ANGLE, "angle", [["1°", 1], ["5°", 5], ["15°", 15], ["45°", 45], ["90°", 90]]],
    [IDC_MODE, "mode", [[LLSTRING(modeClass), 0], [LLSTRING(modeModel), 1]]],
    [IDC_FORMAT, "format", [[LLSTRING(formatList), 0], [LLSTRING(formatSingle), 1], ["SQF", 2], ["attachTo", 3]]]
];

for "_axis" from 0 to 5 do {
    {
        _x params ["_idc", "_sign"];
        private _button = _display displayCtrl (_idc + _axis);
        _button setVariable [QGVAR(change), [_axis, _sign]];
        _button ctrlAddEventHandler ["ButtonClick", {
            params ["_control"];
            (_control getVariable QGVAR(change)) params ["_axis", "_sign"];
            private _combo = TOOL_DISPLAY displayCtrl ([IDC_STEP, IDC_ANGLE] select (_axis > 2));
            private _step = _combo lbValue lbCurSel _combo;
            if (_axis < 3) then { _step = _step / 1000 };
            [_axis, _sign * _step] call FUNC(change);
        }];
    } forEach [[IDC_MINUS, -1], [IDC_PLUS, 1]];

    private _edit = _display displayCtrl (IDC_VALUE + _axis);
    _edit setVariable [QGVAR(axis), _axis];
    _edit ctrlAddEventHandler ["KeyUp", {
        params ["_control"];
        [_control getVariable QGVAR(axis), parseNumber ctrlText _control, true] call FUNC(change);
    }];
};

(_display displayCtrl IDC_PREVIOUS) ctrlAddEventHandler ["ButtonClick", { [((GVAR(session) get "index") - 1) max 0] call FUNC(showClass) }];
(_display displayCtrl IDC_NEXT) ctrlAddEventHandler ["ButtonClick", { call FUNC(saveNext) }];
(_display displayCtrl IDC_COPY) ctrlAddEventHandler ["ButtonClick", { call FUNC(copyAll) }];
(_display displayCtrl IDC_CLOSE) ctrlAddEventHandler ["ButtonClick", { TOOL_DISPLAY closeDisplay 2 }];

[GVAR(session) get "index"] call FUNC(showClass);
