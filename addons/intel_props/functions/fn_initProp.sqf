#include "../script_component.hpp"

/*
* Author: Zorn
* Gives a prop its look when it is created: what its 3DEN attributes say, a random pick for everything else.
* Runs on the server only, so all players see the same. In 3DEN "Random" shows the prop's first look, closed.
*
* Arguments:
* 0: Prop <OBJECT>
*
* Return Value:
* None
*
* Example:
* [_journal] call mum_intel_props_fnc_initProp
*
* Public: No
*/

params [ ["_prop", objNull, [objNull]] ];

if ( isNull _prop || { !isServer && !is3DEN } ) exitWith {};

[
    _prop,
    _prop getVariable [QGVAR(model),   "RANDOM"],
    _prop getVariable [QGVAR(texture), "RANDOM"],
    _prop getVariable [QGVAR(state),   "RANDOM"]
] call FUNC(setLook);
