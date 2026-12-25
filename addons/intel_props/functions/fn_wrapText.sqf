#include "../script_component.hpp"

/*
* Author: Zorn
* Breaks a text into lines for a procedural text texture, which has no line breaks of its own. Needs an interface.
*
* Arguments:
* 0: Text <STRING> - without tags
* 1: Font <STRING>
* 2: Font size, as part of the texture's height <NUMBER>
* 3: Width of a line, as part of the (square) texture's width <NUMBER>
*
* Return Value:
* Lines <ARRAY of STRINGs>
*
* Example:
* ["The white truck came again.", "Caveat", 0.05, 0.65] call mum_intel_props_fnc_wrapText
*
* Public: No
*/

#define TEST_SIZE 0.1

params ["_text", "_font", "_size", "_width"];

// getTextWidth measures in screen units, which are not square
private _limit = _width / _size * TEST_SIZE / (pixelH / pixelW);
private _fnc_width = { _this getTextWidth [_font, TEST_SIZE] };

// splitString would drop the empty lines
private _paragraphs = [];
private _rest = _text regexReplace ["\r/g", ""];
private _break = toString [10];
private _at = _rest find _break;
while { _at >= 0 } do {
    _paragraphs pushBack (_rest select [0, _at]);
    _rest = _rest select [_at + 1];
    _at = _rest find _break;
};
_paragraphs pushBack _rest;

private _lines = [];
{
    private _line = "";
    {
        private _word = _x;
        private _longer = [_line + " " + _word, _word] select (_line isEqualTo "");

        if (_longer call _fnc_width <= _limit) then {
            _line = _longer;
            continue;
        };
        if (_line isNotEqualTo "") then { _lines pushBack _line; };

        // a word that is longer than a line is cut; by characters, select would cut letters like "ä" in half
        private _letters = [];
        {
            if (_letters isNotEqualTo [] && { toString (_letters + [_x]) call _fnc_width > _limit }) then {
                _lines pushBack toString _letters;
                _letters = [];
            };
            _letters pushBack _x;
        } forEach toArray _word;
        _line = toString _letters;
    } forEach (_x splitString (" " + toString [9]));
    _lines pushBack _line;
} forEach _paragraphs;

_lines
