#include "../script_component.hpp"

/*
* Author: Zorn
* Works out what is on the pages of a prop, from its attributes and the text of its intel, and has every machine write it.
* Runs on the server, and in 3DEN.
*
* Arguments:
* 0: Prop <OBJECT>
*
* Return Value:
* None
*
* Example:
* [_journal] call mum_intel_props_fnc_updatePages
*
* Public: No
*/

params [ ["_prop", objNull, [objNull]] ];

if (isNull _prop || { !isClass (configOf _prop >> QGVAR(pages)) }) exitWith {};

private _text = _prop getVariable [QGVAR(intelText), ""];

// Text: illegible handwriting (config textures), or the text itself. An empty page is a text without letters
private _handwriting = switch (toUpper (_prop getVariable [QGVAR(writing), "AUTO"])) do {
    case "HANDWRITING": { true };
    case "NONE":        { _text = ""; false };
    default             { _text isEqualTo "" };
};
if (_handwriting) then { _text = ""; };

// Drawing: "sketch" is the one of the config, everything else a path. The sketch belongs to the handwriting
private _drawing = switch (toUpper (_prop getVariable [QGVAR(drawing), "AUTO"])) do {
    case "SKETCH": { "sketch" };
    case "NONE":   { "" };
    case "CUSTOM": { _prop getVariable [QGVAR(drawingTexture), ""] };
    default        { ["", "sketch"] select _handwriting };
};

private _pages = [_handwriting, _text, _drawing];

if (is3DEN) exitWith { ([_prop] + _pages) call FUNC(writePages) };

// The config already shows handwriting and sketch: nothing to send until something else has been written
if (_pages isEqualTo (_prop getVariable [QGVAR(pagesShown), [true, "", "sketch"]])) exitWith {};
_prop setVariable [QGVAR(pagesShown), _pages];

private _isFirst = isNil { _prop getVariable QGVAR(pagesJIP) };
private _jipID = [QGVAR(pages), netId _prop] joinString "_";
[QGVAR(EH_writePages), [_prop] + _pages, _jipID] call CBA_fnc_globalEventJIP;
if (_isFirst) then {
    _prop setVariable [QGVAR(pagesJIP), _jipID];
    [_jipID, _prop] call CBA_fnc_removeGlobalEventJIP;     // once the prop is deleted
};
