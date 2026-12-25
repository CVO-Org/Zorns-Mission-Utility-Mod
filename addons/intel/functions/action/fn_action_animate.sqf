#include "../../script_component.hpp"

/*
* Author: Zorn
* Opens an intel object while players examine it, and closes it again once the last of them has stopped.
* It stays open once somebody has found the intel. Runs on the machine of the player, global effect.
* Only for objects with a "mum_intel_animation" in their config: the name of an animation source, 0 is closed and 1 is open.
*
* Arguments:
* 0: Intel object <OBJECT>
* 1: Player <OBJECT>
* 2: What the player does <STRING> - "start", "stop" or "found"
*
* Return Value:
* None
*
* Example:
* [_object, player, "start"] call mum_intel_fnc_action_animate
*
* Public: No
*/

// metres. Whoever is further away has left without a word, e.g. because of a lost connection
#define MAX_DISTANCE 10

params ["_object", "_player", "_what"];

// deleted meanwhile
if (isNull _object) exitWith {};

private _animation = getText (configOf _object >> QGVAR(animation));
if (_animation isEqualTo "") exitWith {};

private _examiners = (_object getVariable [QGVAR(examiners), []]) select { _x isNotEqualTo _player && { _x distance _object < MAX_DISTANCE } };

switch (_what) do {
    case "start": {
        // How it lies there when nobody examines it. While it still moves, the last value counts
        private _phase = _object animationSourcePhase _animation;
        if (_examiners isEqualTo [] && { abs (_phase - round _phase) < 0.01 }) then { _object setVariable [QGVAR(restPhase), round _phase, true]; };

        _examiners pushBack _player;
        _object animateSource [_animation, 1];
    };
    case "found": {
        _object setVariable [QGVAR(restPhase), 1, true];
        _object animateSource [_animation, 1];
    };
    default {
        if (_examiners isEqualTo []) then { _object animateSource [_animation, _object getVariable [QGVAR(restPhase), 0]]; };
    };
};

_object setVariable [QGVAR(examiners), _examiners, true];
