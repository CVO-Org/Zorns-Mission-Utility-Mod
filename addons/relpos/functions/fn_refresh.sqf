#include "..\script_component.hpp"

/*
* Author: Zorn
* Shows the session in the scene and in the controls.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_refresh
*
* Public: No
*/

private _display = TOOL_DISPLAY;
private _classes = GVAR(session) get "classes";
private _saved = GVAR(session) get "saved";
private _index = GVAR(session) get "index";
private _class = _classes param [_index, ""];
private _object = GVAR(session) get "object";
private _isPoint = _object isEqualTo "";
private _points = call FUNC(getPoints);
private _focused = focusedCtrl _display;

// scene: one helper per position
private _helperClass = [_object, MARKER_CLASS] select _isPoint;
if (count GVAR(helpers) isNotEqualTo count _points || { GVAR(helpers) findIf { typeOf _x isNotEqualTo _helperClass } >= 0 }) then {
    deleteVehicle GVAR(helpers);
    GVAR(helpers) = _points apply {
        private _helper = createVehicle [_helperClass, ASLToAGL GVAR(scene), [], 0, "CAN_COLLIDE"];
        _helper enableSimulation false;
        _helper allowDamage false;
        _helper
    };
};
{
    _x params ["_offset", "_rotation"];
    private _helper = GVAR(helpers) select _forEachIndex;
    (_rotation call FUNC(getVectors)) params ["_dir", "_up"];
    _helper setVectorDirAndUp [GVAR(target) vectorModelToWorld _dir, GVAR(target) vectorModelToWorld _up];
    _helper setPosWorld (GVAR(target) modelToWorldWorld _offset);
} forEach _points;

// class list, saved ones in green
private _list = _display displayCtrl IDC_CLASSES;
private _rows = [];
for "_row" from 0 to (lbSize _list - 1) do { _rows pushBack (_list lbData _row) };
if (_rows isNotEqualTo _classes) then {
    lbClear _list;
    { _list lbSetData [_list lbAdd _x, _x] } forEach _classes;
};
{
    _list lbSetColor [_forEachIndex, [[1, 1, 1, 1], [0.4, 1, 0.4, 1]] select (([_x] call FUNC(getKey)) in _saved)];
} forEach _classes;
if (_class isNotEqualTo "" && { lbCurSel _list isNotEqualTo _index }) then { _list lbSetCurSel _index };

// current class
(_display displayCtrl IDC_TITLE) ctrlSetText (if (_class isEqualTo "") then { LLSTRING(noClass) } else {
    format ["%1/%2  %3", _index + 1, count _classes, [getText (configFile >> "CfgVehicles" >> _class >> "displayName"), (_class splitString "\") select -1] select (".p3d" in _class)]
});
private _key = [_class] call FUNC(getKey);
private _isModel = ".p3d" in _key;
private _control = _display displayCtrl IDC_CLASSNAME;
_control ctrlSetText (if (_isModel) then {
    format [LLSTRING(modelClasses), (_key splitString "\") select -1, count ((call FUNC(getModels)) getOrDefault [_key, []])]
} else { _class });
_control ctrlSetTooltip _key;

// positions
_list = _display displayCtrl IDC_POINTS;
lbClear _list;
{
    _list lbAdd format ["%1:  %2", _forEachIndex + 1, ((_x select 0) apply { _x toFixed 3 }) joinString "  "];
} forEach _points;
if (GVAR(active) < count _points) then { _list lbSetCurSel GVAR(active) };

// values, but not the field that is being typed in
private _point = _points param [GVAR(active), []];
{
    private _edit = _display displayCtrl (IDC_VALUE + _forEachIndex);
    if (_edit isNotEqualTo _focused) then { _edit ctrlSetText _x };
} forEach (if (_point isEqualTo []) then { ["", "", "", "", "", ""] } else {
    ((_point select 0) apply { _x toFixed 3 }) + ((_point select 1) apply { _x toFixed 1 })
});

// rotation only for objects
{
    for "_axis" from 3 to 5 do { (_display displayCtrl (_x + _axis)) ctrlEnable !_isPoint };
} forEach [IDC_VALUE, IDC_MINUS, IDC_PLUS];
(_display displayCtrl IDC_ANGLE) ctrlEnable !_isPoint;

(_display displayCtrl IDC_PREVIEW) ctrlSetText ([[_class] select { _x isNotEqualTo "" }] call FUNC(format));
