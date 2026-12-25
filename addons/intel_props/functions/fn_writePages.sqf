#include "../script_component.hpp"

/*
* Author: Zorn
* Puts text and drawing on the pages of a prop, see mum_intel_props_pages in its config. Local effect:
* setObjectTextureGlobal is not used, the engine may turn the path, and so the text, into small letters.
* The text is written in the largest size with which it fits. What doesn't fit in the smallest one is cut off.
*
* Arguments:
* 0: Prop <OBJECT>
* 1: Illegible handwriting instead of the text? <BOOL>
* 2: Text <STRING>
* 3: Drawing <STRING> - "sketch", "" for none, or the path of a texture
*
* Return Value:
* None
*
* Example:
* [_journal, false, "14.03. The white truck came again.", ""] call mum_intel_props_fnc_writePages
*
* Public: No
*/

params [
    ["_prop",        objNull, [objNull]],
    ["_handwriting", true,    [true]   ],
    ["_text",        "",      [""]     ],
    ["_drawing",     "",      [""]     ]
];

if (isNull _prop || { !hasInterface }) exitWith {};

private _config     = configOf _prop;
private _pages      = _config >> QGVAR(pages);
private _selections = getArray (_config >> "hiddenSelections");
private _default    = getArray (_config >> "hiddenSelectionsTextures");

// Drawing
private _drawingIndex = _selections find getText (_pages >> "drawing");
if (_drawingIndex >= 0) then {
    private _texture = _drawing;
    if (_drawing isEqualTo "sketch") then { _texture = _default select _drawingIndex; };
    // paths of mods start with a backslash, procedural textures with #, everything else is a file of the mission
    if !(_drawing isEqualTo "sketch" || { (_drawing select [0, 1]) in ["", "\", "#"] }) then { _texture = getMissionPath _drawing; };
    _prop setObjectTexture [_drawingIndex, _texture];
};

// Text
private _textSelections = getArray (_pages >> "text");
if (_handwriting) exitWith {
    {
        private _index = _selections find _x;
        _prop setObjectTexture [_index, _default select _index];
    } forEach _textSelections;
};

// Plain text: <br/> are line breaks, other tags go
_text = _text regexReplace ["<br *\x2F?>/gi", endl];
_text = _text regexReplace ["<[^>]*>/g", ""];
{ _text = _text regexReplace _x; } forEach [["&lt;/gi", "<"], ["&gt;/gi", ">"], ["&quot;/gi", "''"], ["&nbsp;/gi", " "], ["&amp;/gi", "&"]];
// what would end the text or its line in the texture's description
_text = _text regexReplace ["""/g", "''"];
_text = (_text splitString "\") joinString "/";
_text = trim _text;

private _font       = getText   (_pages >> "font");
private _sizes      = getArray  (_pages >> "sizes");
private _lineHeight = getNumber (_pages >> "lineHeight");
private _width      = getNumber (_pages >> "width");
private _heights    = getArray  (_pages >> "heights");
private _last       = count _heights - 1;
if (_drawing isNotEqualTo "") then { _heights set [_last, getNumber (_pages >> "heightAboveDrawing")]; };

private _size  = 0;
private _lines = [];
private _space = [];
{
    _size  = _x;
    _space = _heights apply { floor (_x / (_size * _lineHeight)) };
    private _total = 0;
    { _total = _total + _x; } forEach _space;

    _lines = [_text, _font, _size, _width] call FUNC(wrapText);
    if (count _lines <= _total) exitWith {};

    if (_forEachIndex isEqualTo (count _sizes - 1)) then {
        _lines resize _total;
        _lines set [_total - 1, "..."];
    };
} forEach _sizes;

{
    private _count = _space select _forEachIndex;
    private _page  = _lines select [0, _count];
    _lines = _lines select [_count, count _lines];

    private _texture = "";
    if (_page joinString "" isNotEqualTo "") then {
        _texture = format [
            "#(argb,1024,1024,4)text(0,0,""%1"",%2,""#00000000"",""%3"",""%4"")",
            _font, _size, getText (_pages >> "color"), _page joinString "\n"
        ];
    };
    _prop setObjectTexture [_selections find _x, _texture];
} forEach _textSelections;
