#include "../../script_component.hpp"

/*
* Author: Zorn
* Function to create an Intel Item. Server only - does nothing on clients.
*
* Arguments:
* 0: _object        <OBJECT>
*           Object which shall be the intel.
*
* 1: _intelTitle    <STRING>
*           The title of the Intel piece.
*
* 2: _intelContent  <STRING>
*           Content of the Intel - Can be very simple String or can be formatted as Structured Text.
*           Needs to be a String, not text.
*
* 3: _intelGroup    <STRING>  <OPTIONAL> <DEFAULT: "General">
*           Group Name of the Intel - Only used for the Intel Summary Feature. Can be, for Example, Location based or Type Based.
*
* 4: _removeObject  <BOOLEAN> <OPTIONAL> <DEFAULT: false>
*           Whether the object gets deleted once it has been picked up or not.
*
* 5: _actionTitle   <STRING>  <OPTIONAL> <DEFAULT: "Gather Intel">
*           String to be used for the Ace Action and Progress Bar.
*
* 6: _actionDuration <NUMBER>  <OPTIONAL> <DEFAULT: 15>
*           Duration of the Progressbar in Seconds. Reduced to 1 second in the Eden Editor preview.
*
* 7: _actionSound   <STRING>  <OPTIONAL> <DEFAULT: "AUTO">
*           Can be "BODY", "KEYBOARD" or "AUTO".
*           "AUTO" will check if Object is like Laptop or similar.
*           Defines the Type of Sound during the Progressbar.
*
* 8: _shareWith     <STRING>  <OPTIONAL> <DEFAULT: "DEFAULT">
*           Can be "GLOBAL", "SIDE", "GROUP", "UNIT", "DEFAULT".
*           "DEFAULT" will reference CBA Setting defined default.
*           Defines who the intel is being shared with once it is picked up. See readme.
*
*
* Return Value:
* Success? <BOOLEAN>
*
* Events:
* Raises the server event "mum_intel_api_intelRegistered" with [Intel ID, Object, Intel Group, Intel Title]. See readme.
*
* Example:
* [this, "Secret Documents", "We, the bad guys, will attack the good guys tonight at checkpoint charlie!"] call MUM_intel_fnc_createIntel;
*
* Public: Yes
*/


if !(isServer) exitWith {};

params [
    ["_object",             objNull,                [objNull]      ],
    ["_intelTitle",         "Diary Record Title",   [""]           ],
    ["_intelContent",       "Diary Body",           [""]           ],
    ["_intelGroupName",     "General",              [""]           ],
    ["_removeObject",       false,                  [true]         ],
    ["_actionTitle",        "Gather Intel",         [""]           ],
    ["_actionDuration",     15,                     [0]            ],
    ["_actionSound",        "AUTO",                 [""]           ],   // "AUTO", "BODY", "KEYBOARD"
    ["_shareWith",          "DEFAULT",              [""]           ]    // "GLOBAL", "SIDE", "GROUP", "UNIT", "DEFAULT"
];


if (isNull _object) exitWith { false };

_actionDuration = _actionDuration max 1;

// Store Intel in
private _intelCatalog = [QGVAR(catalog)] call EFUNC(catalog,getCatalog);
private _id = [QPREFIX, QCOMPONENT, count keys _intelCatalog] joinString "_";

// Earlier versions of the modules stored the misspelled value "KEYOARD"
if (_actionSound isEqualTo "KEYOARD") then { _actionSound = "KEYBOARD"; };

// Check if object is type of Laptop, Keyboard or alike
if (_actionSound isEqualTo "AUTO") then {
    private _laptops = [
        "Land_Laptop_F",
        "Land_Laptop_unfolded_F",
        "Land_Laptop_02_F",
        "Land_Laptop_03_base_F",
        "Land_MultiScreenComputer_01_base_F",
        "Land_PCSet_01_case_F",
        "Land_PCSet_01_keyboard_F",
        "Land_PCSet_01_mouse_F",
        "Land_PCSet_01_mousepad_base_F",
        "Land_PCSet_01_screen_F",
        "Land_IPPhone_01_base_F",
        "Item_Laptop_Unfolded",
        "Item_Laptop_Closed"
    ];
    _actionSound = ["KEYBOARD", "BODY"] select (_laptops findIf { _object isKindOf _x } == -1);
};

// Debug Mode
if ( is3DENPreview ) then { _str = format ["intel entry created: %1 - %2", _id, _object]; systemChat _str; _actionDuration = 1; };

// Create CBA Namespace for shared & jip compatible data.
private _namespace = true call CBA_fnc_createNamespace;

{
    _namespace setVariable [ _x#0, _x#1, true ];
} forEach [
    ["id",              _id             ],
    ["object",          _object         ],
    ["objectRemove",    _removeObject   ],
    ["actionTitle",     _actionTitle    ],
    ["actionSound",     _actionSound    ],
    ["actionDuration",  _actionDuration ],
    ["intelTitle",      _intelTitle     ],
    ["intelContent",    _intelContent   ],
    ["intelGroup",      _intelGroupName ],
    ["shareWith",       _shareWith      ],
    // Internal
    ["found",        false  ],    // Local cache, shall never be published
    ["foundByAll",   false  ],
    ["foundBySide",  []     ],
    ["foundByGroup", []     ],
    ["foundByUnit",  []     ],    // Every unit that found the intel
    ["foundLog",     []     ]     // Each accepted find: [Finder <OBJECT>, Name <STRING>, CBA_missionTime <NUMBER>]
];

missionNamespace setVariable [_id, _namespace, true];

// Link the object (and its variable name, if it has one) to the intel id - used by the public API, see FUNC(getIntelId)
_object setVariable [QGVAR(id), _id, true];

private _varName = vehicleVarName _object;
if (_varName isNotEqualTo "") then {
    private _varNames = missionNamespace getVariable [QGVAR(varNames), createHashMap];
    _varNames set [_varName, _id];
    missionNamespace setVariable [QGVAR(varNames), _varNames, true];
};

[ QGVAR(EH_addIntelAction), [_object, _id, _actionTitle, _actionSound, _actionDuration], _object] call CBA_fnc_globalEventJIP;


// Update Public Intel Catalog
_intelCatalog set [_id, _namespace];
missionNamespace setVariable [QGVAR(catalog), _intelCatalog, true];

// Public API Event - Intel registered. Server only.
// Intel created by Eden modules is registered during the mission init, before initServer.sqf has run.
// The event is held back until the mission runs, so handlers added in initServer.sqf receive it as well.
private _eventArgs = [_id, _object, _intelGroupName, _intelTitle];
if (time > 0) then {
    [QGVAR(api_intelRegistered), _eventArgs] call CBA_fnc_localEvent;
} else {
    [
        { time > 0 },
        { [QGVAR(api_intelRegistered), _this] call CBA_fnc_localEvent; },
        _eventArgs
    ] call CBA_fnc_waitUntilAndExecute;
};

true
