#include "..\script_component.hpp"

/*
* Author: Zorn
* Text of the positions of some list entries in the chosen format, ready to paste.
* Set per model, the config has the classes that pass them on to all others with that model.
*
* Arguments:
* 0: Entries of the list <ARRAY>
*
* Return Value:
* Text <STRING>
*
* Example:
* [["C_Van_01_fuel_F"]] call mum_relpos_fnc_format
*
* Public: No
*/

params ["_classes"];

private _entry = GVAR(session) get "entry";
private _object = GVAR(session) get "object";
private _format = GVAR(session) get "format";
private _allPoints = GVAR(session) get "points";

// toFixed: no scientific notation. Values that round to zero lose their minus sign.
private _fnc_vector = {
    params ["_vector", "_open", "_close"];
    _open + ((_vector apply {
        private _text = _x toFixed 3;
        [_text, "0.000"] select (_text isEqualTo "-0.000")
    }) joinString ", ") + _close
};

// a point is a position, an object is position, direction and up vector
private _fnc_points = {
    params ["_class", "_open", "_close"];
    (_allPoints getOrDefault [_class, []]) apply {
        _x params ["_offset", "_rotation"];
        private _text = [_offset, _open, _close] call _fnc_vector;
        if (_object isNotEqualTo "") then {
            (_rotation call FUNC(getVectors)) params ["_dir", "_up"];
            _text = _open + ([_text, [_dir, _open, _close] call _fnc_vector, [_up, _open, _close] call _fnc_vector] joinString ", ") + _close;
        };
        _text
    }
};

// per model several entries can share their positions
_classes = _classes apply { [_x] call FUNC(getKey) };
_classes = (_classes arrayIntersect _classes) select { (_allPoints getOrDefault [_x, []]) isNotEqualTo [] };
if (_classes isEqualTo []) exitWith { "" };

if (_format isEqualTo 2) exitWith {
    "[" + endl + ((_classes apply {
        format ["    [""%1"", [%2]]", _x, ([_x, "[", "]"] call _fnc_points) joinString ", "]
    }) joinString ("," + endl)) + endl + "]"
};

if (_format isEqualTo 3) exitWith {
    private _lines = [];
    {
        _lines pushBack ("// _target: " + _x);
        {
            _x params ["_offset", "_rotation"];
            (_rotation call FUNC(getVectors)) params ["_dir", "_up"];
            _lines pushBack format ["_object attachTo [_target, %1];", [_offset, "[", "]"] call _fnc_vector];
            if (_object isNotEqualTo "") then {
                _lines pushBack format ["_object setVectorDirAndUp [%1, %2];", [_dir, "[", "]"] call _fnc_vector, [_up, "[", "]"] call _fnc_vector];
            };
        } forEach (_allPoints get _x);
    } forEach _classes;
    _lines joinString endl
};

// config: base classes before the classes that inherit from them, all other parents declared on top
private _config = configFile >> "CfgVehicles";
private _unused = [];
private _sources = createHashMap; // class: key of its positions
{
    if (".p3d" in _x) then {
        private _key = _x;
        private _users = [_key, _entry] call FUNC(getModelClasses);
        { _sources set [_x, _key] } forEach _users;
        if (_users isEqualTo []) then { _unused pushBack _key };
    } else {
        _sources set [_x, _x];
    };
} forEach _classes;

private _sorted = keys _sources apply {
    private _depth = 0;
    private _parent = _config >> _x;
    while { _parent = inheritsFrom _parent; !isNull _parent } do { _depth = _depth + 1 };
    [_depth, _x]
};
_sorted sort true;

private _fnc_value = {
    private _positions = [_this, "{", "}"] call _fnc_points;
    private _value = _positions joinString ", ";
    if (_format isEqualTo 0 || { count _positions > 1 }) then { _value = "{" + _value + "}" };
    format ["%1[] = %2;", _entry, _value]
};

private _parents = [];
private _lines = [];
{
    private _class = _x select 1;
    private _key = _sources get _class;
    private _parent = configName inheritsFrom (_config >> _class);
    if (_parent isNotEqualTo "" && { !(_parent in _sources) }) then { _parents pushBackUnique _parent };

    if (".p3d" in _key) then { _lines pushBack ("    // " + _key) };
    _lines pushBack (if (_parent isEqualTo "") then { format ["    class %1 {", _class] } else { format ["    class %1: %2 {", _class, _parent] });
    _lines pushBack ("        " + (_key call _fnc_value));
    _lines pushBack "    };";
} forEach _sorted;

if (_lines isNotEqualTo []) then {
    _lines = ["class CfgVehicles {"] + (_parents apply { format ["    class %1;", _x] }) + _lines + ["};"];
};
// models without a class have no place in CfgVehicles
{ _lines append ["// " + _x, _x call _fnc_value] } forEach _unused;
_lines joinString endl
