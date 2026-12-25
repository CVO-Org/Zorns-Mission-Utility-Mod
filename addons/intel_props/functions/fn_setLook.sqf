#include "../script_component.hpp"

/*
* Author: Zorn
* Changes the look of an intel prop. Global effect, also for players who join later: call it on one machine only.
* The names are the classes in mum_intel_props_models and mum_intel_props_textures of the prop's config.
*
* Arguments:
* 0: Prop <OBJECT>
* 1: Model <STRING> (default: "") - e.g. "strap", "elastic", "RANDOM", "" keeps the current one
* 2: Texture <STRING> (default: "") - e.g. "brown", "black", "blood", "RANDOM", "" keeps the current one
* 3: State <STRING> (default: "") - "closed", "open", "RANDOM", "" keeps the current one
*
* Return Value:
* Success? <BOOL>
*
* Example:
* [_journal, "elastic", "black", "open"] call mum_intel_props_fnc_setLook
*
* Public: Yes
*/

params [
    ["_prop",    objNull, [objNull]],
    ["_model",   "",      [""]     ],
    ["_texture", "",      [""]     ],
    ["_state",   "",      [""]     ]
];

if (isNull _prop) exitWith { false };

private _config = configOf _prop;

// "RANDOM" -> one of the names. 3DEN always shows the first one, or the prop would change with every click on OK
private _fnc_pick = {
    params ["_value", "_names"];
    if (toUpper _value isNotEqualTo "RANDOM") exitWith { toLower _value };
    if (is3DEN) then { _names param [0, ""] } else { selectRandom _names }
};

private _models   = configProperties [_config >> QGVAR(models),   "isClass _x"] apply { toLower configName _x };
private _textures = configProperties [_config >> QGVAR(textures), "isClass _x"] apply { toLower configName _x };
private _states   = ["closed", "open"];

_model   = [_model,   _models]   call _fnc_pick;
_texture = [_texture, _textures] call _fnc_pick;
_state   = [_state,   _states]   call _fnc_pick;

private _success = true;

if (_model isNotEqualTo "") then {
    if !(_model in _models) exitWith {
        WARNING_2("Unknown model %1 for %2",_model,typeOf _prop);
        _success = false;
    };
    {
        _x params ["_source", "_phase"];
        _prop animateSource [_source, _phase, true];
    } forEach getArray (_config >> QGVAR(models) >> _model >> "animate");

    if (!is3DEN) then { _prop setVariable [QGVAR(model), _model, true]; };
};

if (_texture isNotEqualTo "") then {
    if !(_texture in _textures) exitWith {
        WARNING_2("Unknown texture %1 for %2",_texture,typeOf _prop);
        _success = false;
    };
    // an own picture replaces the one of the texture
    private _picture = _prop getVariable [QGVAR(picture), ""];
    private _pictureIndex = if (_picture isEqualTo "") then { -1 } else { getArray (_config >> "hiddenSelections") find "picture" };
    // the game finds files of the mission by their relative path, on every machine in its own mission folder. The editor needs the whole path
    if (is3DEN && { !((_picture select [0, 1]) in ["", "\", "#"]) }) then { _picture = getMissionPath _picture; };
    {
        _prop setObjectTextureGlobal [_forEachIndex, [_x, _picture] select (_forEachIndex isEqualTo _pictureIndex)];
    } forEach getArray (_config >> QGVAR(textures) >> _texture >> "textures");

    if (!is3DEN) then { _prop setVariable [QGVAR(texture), _texture, true]; };
};

if (_state isNotEqualTo "") then {
    if !(_state in _states) exitWith {
        WARNING_2("Unknown state %1 for %2",_state,typeOf _prop);
        _success = false;
    };
    private _source = getText (_config >> QEGVAR(intel,animation));
    if (_source isNotEqualTo "") then {
        _prop animateSource [_source, parseNumber (_state isEqualTo "open"), true];
    };

    if (!is3DEN) then { _prop setVariable [QGVAR(state), _state, true]; };
};

_success
