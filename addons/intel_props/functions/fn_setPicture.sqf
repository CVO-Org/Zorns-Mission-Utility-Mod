#include "../script_component.hpp"

/*
* Author: Zorn
* Shows an own picture on a photo or identity papers. Global effect, also for players who join later: call it on one machine only.
* "Intel Item - Photo" does this by itself with its custom image.
*
* Arguments:
* 0: Prop <OBJECT>
* 1: Picture <STRING> - path of a square texture: a file of the mission, or of a mod if it starts with a backslash.
*    "" brings back the picture that belongs to the prop's texture
*
* Return Value:
* Success? <BOOL>
*
* Example:
* [_photo, "images\bridge_co.paa"] call mum_intel_props_fnc_setPicture
*
* Public: Yes
*/

params [
    ["_prop",    objNull, [objNull]],
    ["_picture", "",      [""]     ]
];

if (isNull _prop || { !("picture" in getArray (configOf _prop >> "hiddenSelections")) }) exitWith { false };

_prop setVariable [QGVAR(picture), _picture, true];

// Before initProp has run there is no texture yet, it will show the picture itself
[_prop, "", _prop getVariable [QGVAR(texture), ""]] call FUNC(setLook)
