#include "../../script_component.hpp"

/*
* Author: Zorn
* Statement of the ACE intel action - runs the progress bar with sounds and reports the find to the server on completion.
* Objects with a "mum_intel_animation" in their config (the name of an animation source, e.g. a journal that opens) play it meanwhile.
* It is taken back when the player aborts, and stays once the intel has been found.
* The progress bar is aborted if the player is incapacitated, the object is gone or the intel has been shared with the player in the meantime.
*
* Arguments:
* 0: Intel object <OBJECT>
* 1: Player <OBJECT>
* 2: Action arguments <ARRAY>
*    0: Intel ID <STRING>
*    1: Action title <STRING>
*    2: Action sound - "BODY" or "KEYBOARD", anything else plays no sound <STRING>
*    3: Action duration in seconds <NUMBER>
*
* Return Value:
* None
*
* Example:
* [_object, player, ["mum_intel_0", "Gather Intel", "BODY", 15]] call mum_intel_fnc_action_statement
*
* Public: No
*/

#define MAX_DISTANCE 3
#define MIN_SOUND_DELAY 1
#define MID_SOUND_DELAY 2
#define MAX_SOUND_DELAY 4


params ["_object", "_player", "_args"];
_args params ["_id", "_actionTitle", "_actionSound", "_actionDuration"];

// Prep Sound
private _actionSounds = switch (toUpper _actionSound) do {
    case "BODY": { ["OMIntelGrabBody_01", "OMIntelGrabBody_02", "OMIntelGrabBody_03"] };
    case "KEYBOARD": { ["OMIntelGrabPC_01", "OMIntelGrabPC_02", "OMIntelGrabPC_03", "OMIntelGrabLaptop_01", "OMIntelGrabLaptop_02", "OMIntelGrabLaptop_03"] };
    default { [] };
};

if (_actionSounds isNotEqualTo []) then { _object setVariable [QGVAR(nextTimeForSound), CBA_missionTime]; };

// Open the object while it is being examined
private _animation = getText (configOf _object >> QGVAR(animation));
private _animationPhase = 0;
if (_animation isNotEqualTo "") then {
    _animationPhase = round (_object animationSourcePhase _animation);
    _object animateSource [_animation, 1];
};


// ACE Progress Bar
[
    // * 0: Total Time (in game "time" seconds) <NUMBER>
    _actionDuration,

    // * 1: Arguments, passed to condition, fail and finish <ARRAY>
    [_object, _player, _id, _actionSounds, _animation, _animationPhase],

    // * 2: On Finish: Code called or STRING raised as event. <CODE, STRING>
    {
        params ["_args", "", "", ""];
        _args params ["_object", "_player", "_id"];

        // Tell Server its been found
        [QGVAR(EH_intelFound), [_id, _player]] call CBA_fnc_serverEvent;

        // Handle SoundFXs
        _object setVariable [QGVAR(nextTimeForSound), nil];
    },

    // * 3: On Failure: Code called or STRING raised as event. <CODE, STRING>
    {
        params ["_args", "", "", ""];
        _args params ["_object", "_player", "_id", "", "_animation", "_animationPhase"];
        _object setVariable [QGVAR(nextTimeForSound), nil];

        // Close it again - unless somebody else has shared the intel in the meantime
        if (_animation isNotEqualTo "" && { !isNull _object } && { !([_player, _id] call FUNC(hasBeenFoundByUnit)) }) then {
            _object animateSource [_animation, _animationPhase];
        };
    },

    // * 4: Localized Title <STRING> (default: "")
    _actionTitle,

    // * 5: Code to check each frame <CODE> (default: {true})
    {
        params ["_args", "", "", ""];
        _args params ["_object", "_player", "_id", "_actionSounds"];

        if (
            !(lifeState _player in ["HEALTHY", "INJURED"])
            ||
            {
                isNull _object
                ||
                {
                    [_player, _id] call FUNC(hasBeenFoundByUnit)
                }
            }
        ) exitWith { false };

        private _time = CBA_missionTime;
        private _nextTimeForSound = _object getVariable [QGVAR(nextTimeForSound), _time];

        if (_time > _nextTimeForSound) then {

            [_object, selectRandom _actionSounds, 25, true, true, 0.15] call CBA_fnc_globalSay3D;

            private _nextDelay = random [MIN_SOUND_DELAY, MID_SOUND_DELAY, MAX_SOUND_DELAY];
            _object setVariable [QGVAR(nextTimeForSound), _time + _nextDelay];
        };

        // return: Can Continue Progressbar?
        true
    }
] call ace_common_fnc_progressBar;
