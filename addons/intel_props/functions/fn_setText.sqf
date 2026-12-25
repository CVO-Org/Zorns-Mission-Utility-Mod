#include "../script_component.hpp"

/*
* Author: Zorn
* Writes a text on the pages of an intel prop. Server only, global effect, also for players who join later.
* The intel modules do this by themselves with the text of the intel.
* Without a drawing the text may use all of the last page, with one only the part above it.
* The prop's 3DEN attributes "Writing" and "Drawing" decide whether the text and drawing are shown.
*
* Arguments:
* 0: Prop <OBJECT>
* 1: Text <STRING> - line breaks and <br/> are kept, other tags are removed. "" brings back the illegible handwriting
* 2: Drawing <STRING> (default: "") - "" keeps the current one, "AUTO", "SKETCH", "NONE" or the path of a transparent texture (2:1):
*    a file of the mission, or of a mod if it starts with a backslash
*
* Return Value:
* Success? <BOOL>
*
* Example:
* [_journal, "14.03.<br/>The white truck came again.", "data\my_drawing_ca.paa"] call mum_intel_props_fnc_setText
*
* Public: Yes
*/

params [
    ["_prop",    objNull, [objNull]],
    ["_text",    "",      [""]     ],
    ["_drawing", "",      [""]     ]
];

if (!isServer || { isNull _prop }) exitWith { false };

_prop setVariable [QGVAR(intelText), _text];

if (_drawing isNotEqualTo "") then {
    if (toUpper _drawing in ["AUTO", "SKETCH", "NONE"]) then {
        _prop setVariable [QGVAR(drawing), toUpper _drawing, true];
    } else {
        _prop setVariable [QGVAR(drawing), "CUSTOM", true];
        _prop setVariable [QGVAR(drawingTexture), _drawing, true];
    };
};

[_prop] call FUNC(updatePages);

true
