// Intel prop shots: pictures of the intel props, in Screenshots\mum_intel_props\<name>.png:
//   journal_<model>_<texture>_<state>   every look; journal_spine, _standing, _10m, _moving_1/2, _vanilla, _random
//   <prop>_<model>_<texture>_<state>    the other props, <prop>_text with the text of an intel item
//   pages_<case>                        text of an intel item on the pages
// Also checks looks, random picks and the animation of the intel action: "check|<name>|PASSED or FAILED|<value>" lines.
// The RPT gets "[MUM][propshots] ..." lines: one "shot|<name>|true" per picture, "done|true" at the end.
// Screenshots need HDR quality >= 16 and no -profiles parameter. The screenshot command leaves out the UI.
//
// Run it chained last, after a modset:  hemtt launch default propshots

if !( hasInterface ) exitWith {};

// the backslash written as a character code, so no tool reads it as an escape
#define FOLDER ("mum_intel_props" + toString [92])

propshots_fnc_log = { diag_log text ("[MUM][propshots] " + (_this joinString "|")); };

// a moment after the camera jumps (camCommit 0) for the motion blur to settle, and a few frames after the shot, as the
// file is written a few frames later - moving on too early puts the next view into it
propshots_fnc_shot = {
    params ["_name"];
    uiSleep 0.6;
    private _ok = screenshot (FOLDER + _name + ".png");
    if !( _ok ) then { ["ERROR", "screenshot failed", _name] call propshots_fnc_log; };
    private _frame = diag_frameNo;
    waitUntil { diag_frameNo > _frame + 2 };
    ["shot", _name, str _ok] call propshots_fnc_log;
    if !( isNil "ace_common_MENU_ppHandle_GUI_BLUR_SCREEN" ) then { ["WARNING", "blurred by an open menu", _name] call propshots_fnc_log; };
    _ok
};

// the camera from a point to a point, both in world (AGL) positions
propshots_fnc_aim = {
    params ["_cam", "_from", "_to", ["_fov", 0.75]];
    _cam camSetPos _from;
    _cam camSetTarget _to;
    _cam camSetFov _fov;
    _cam camCommit 0;
};

[] spawn {
    if ( isClass (configFile >> "CfgPatches" >> "cba_settings") ) then {
        waitUntil { missionNamespace getVariable ["cba_settings_ready", false] };
    };
    waitUntil { !isNull player && { time > 1 } };
    uiSleep 1;

    // fixed light and weather, so pictures of different runs compare
    setDate [2035, 6, 21, 12, 0];
    0 setFog 0;
    0 setOvercast 0;
    forceWeatherChange;
    showCinemaBorder false;
    cameraEffectEnableHUD false;
    // the Windows key opens the ACE menu. If the game loses the focus with it, the menu stays open and blurs every picture after it
    ace_interact_menu_menuBackground = 0;
    ace_interact_menu_menuBackgroundSelf = 0;

    // --- scene: away from the player, on the VR ground
    private _origin = (getPosATL player) vectorAdd [0, 40, 0];
    _origin set [2, 0];
    private _spawned = [];
    private _class = "mum_intel_props_journal_personal";

    propshots_fnc_check = {
        params ["_name", "_ok", ["_info", ""]];
        ["check", _name, ["FAILED", "PASSED"] select _ok, str _info] call propshots_fnc_log;
    };

    private _fnc_create = {
        params ["_offset", "_look"];
        private _prop = createVehicle [_class, [0, 0, 0], [], 0, "CAN_COLLIDE"];
        _prop setPosATL (_origin vectorAdd _offset);
        if (_look isNotEqualTo []) then { ([_prop] + _look) call mum_intel_props_fnc_setLook; };
        _spawned pushBack _prop;
        _prop
    };

    private _cam = "camera" camCreate (_origin vectorAdd [0, -1, 1]);
    _cam cameraEffect ["internal", "back"];

    // every model x texture x state, one at a time
    private _prop = [[0, 0, 0], ["strap", "brown", "closed"]] call _fnc_create;
    uiSleep 1;
    {
        private _model = _x;
        {
            private _texture = _x;
            {
                [_prop, _model, _texture, _x] call mum_intel_props_fnc_setLook;
                private _target = [[0, 0, 0], [-0.07, 0, 0]] select (_x == "open");
                [_cam, _prop modelToWorld [0.12, -0.36, 0.33], _prop modelToWorld _target, 0.7] call propshots_fnc_aim;
                uiSleep 1;
                [["journal", _model, _texture, _x] joinString "_"] call propshots_fnc_shot;
            } forEach ["closed", "open"];
        } forEach ["brown", "black", "blood"];
    } forEach ["strap", "elastic"];

    // half way open, the spine, from standing height, 10 m away
    [_prop, "strap", "brown", "closed"] call mum_intel_props_fnc_setLook;
    uiSleep 0.5;
    [_cam, _prop modelToWorld [-0.35, -0.25, 0.12], _prop modelToWorld [0, 0, 0.01], 0.7] call propshots_fnc_aim;
    ["journal_spine"] call propshots_fnc_shot;
    [_cam, _prop modelToWorld [0.25, -1.4, 1.7], _prop modelToWorld [0, 0, 0], 0.7] call propshots_fnc_aim;
    ["journal_standing"] call propshots_fnc_shot;
    [_cam, _prop modelToWorld [0, -10, 1.7], _prop modelToWorld [0, 0, 0], 0.3] call propshots_fnc_aim;
    ["journal_10m"] call propshots_fnc_shot;
    [_cam, _prop modelToWorld [0.12, -0.45, 0.4], _prop modelToWorld [-0.05, 0, 0.05], 0.7] call propshots_fnc_aim;
    _prop animateSource ["open", 1];
    { uiSleep 0.05; [_x] call propshots_fnc_shot; } forEach ["journal_moving_1", "journal_moving_2"];
    uiSleep 2;
    ["animation reaches 1", _prop animationSourcePhase "open" > 0.99, _prop animationSourcePhase "open"] call propshots_fnc_check;

    // next to vanilla objects
    private _x0 = 0.35;
    {
        private _other = createVehicle [_x, [0, 0, 0], [], 0, "CAN_COLLIDE"];
        _other setPosATL (_origin vectorAdd [_x0, 0, 0]);
        _spawned pushBack _other;
        _x0 = _x0 + 0.35;
    } forEach ["Land_Notepad_F", "Land_File1_F"];
    [_prop, "strap", "brown", "closed"] call mum_intel_props_fnc_setLook;
    [_cam, _origin vectorAdd [0.35, -0.8, 0.7], _origin vectorAdd [0.35, 0, 0], 0.7] call propshots_fnc_aim;
    uiSleep 1;
    ["journal_vanilla"] call propshots_fnc_shot;

    // config and model
    ["action point", _prop selectionPosition "action" isNotEqualTo [0, 0, 0], _prop selectionPosition "action"] call propshots_fnc_check;
    (boundingBoxReal [_prop, "Geometry"]) params ["_lo", "_hi"];
    ["size", abs ((_hi select 1) - (_lo select 1) - 0.21) < 0.02, [_lo, _hi]] call propshots_fnc_check;
    ["unknown name is refused", !([_prop, "nonsense"] call mum_intel_props_fnc_setLook)] call propshots_fnc_check;

    // text on the pages: short, long, with special characters, above a drawing, empty, and the handwriting again
    private _short = "14.03. - The white truck came again tonight. Four crates, no papers. Marek says to let it through and ask nothing.<br/><br/>16.03. - They moved the radio to the OLD MILL.";
    private _long = _short;
    for "_i" from 1 to 5 do { _long = _long + "<br/><br/>" + str (16 + _i) + ".03. - Nothing on the road all day. The new officer counts the fuel cans every evening and writes the number down twice."; };
    private _special = "<font color='#ff0000'>Tags are gone</font><br/>He said ""wait"", 50% (maybe), a\b; c, d #5<br/>äöüß ÄÖÜ é ñ č ř ž<br/>Привет, мост<br/>Donaudampfschifffahrtsgesellschaftskapitänsmütze";
    private _pages = createVehicle [_class, [0, 0, 0], [], 0, "CAN_COLLIDE"];
    _pages setPosATL (_origin vectorAdd [-3, 0, 0]);
    _spawned pushBack _pages;
    [_cam, _pages modelToWorld [-0.075, -0.12, 0.33], _pages modelToWorld [-0.075, 0, 0], 0.7] call propshots_fnc_aim;
    {
        _x params ["_name", "_look", "_text", "_drawing"];
        ([_pages] + _look + ["open"]) call mum_intel_props_fnc_setLook;
        [_pages, _text, _drawing] call mum_intel_props_fnc_setText;
        uiSleep 1.5;
        ["pages_" + _name] call propshots_fnc_shot;
        ["textures " + _name, "true", (getObjectTextures _pages) select [2, 3]] call propshots_fnc_log;
    } forEach [
        ["short",       ["strap", "brown"],   _short,   "AUTO"],
        ["long",        ["elastic", "black"], _long,    "AUTO"],
        ["cut",         ["strap", "blood"],   _long + "<br/>" + _long + "<br/>" + _long, "AUTO"],
        ["special",     ["strap", "brown"],   _special, "AUTO"],
        ["sketch",      ["strap", "brown"],   _long,    "SKETCH"],
        ["own_drawing", ["strap", "brown"],   _short,   "#(argb,8,8,3)color(1,0,0,0.3,ca)"],
        ["handwriting", ["strap", "brown"],   "",       "AUTO"]
    ];
    _pages setVariable ["mum_intel_props_writing", "NONE", true];
    [_pages] call mum_intel_props_fnc_updatePages;
    uiSleep 1;
    ["pages_empty"] call propshots_fnc_shot;
    ["empty pages", (getObjectTextures _pages) select [2, 3] isEqualTo ["", "", ""], (getObjectTextures _pages) select [2, 3]] call propshots_fnc_check;

    // an intel item writes its text, but not its description
    private _note = [[-3, 1, 0], ["strap", "brown", "open"]] call _fnc_create;
    [_note, "Test", "Note", "GREY DESCRIPTION", "The Bridge Is Mined"] call mum_intel_fnc_createIntelHandwrittenNote;
    uiSleep 1;
    private _written = (getObjectTextures _note) select 2;
    ["the intel's text is on the pages, with its capitals", "The Bridge Is Mined" in _written && { !("GREY" in _written) }, _written] call propshots_fnc_check;

    // the other props: every texture, both models, closed and open, and a text on those with pages
    {
        _x params ["_type", "_models", "_textures", "_distance", "_hasPages", "_length"];
        private _other = createVehicle ["mum_intel_props_" + _type, [0, 0, 0], [], 0, "CAN_COLLIDE"];
        _other setPosATL (_origin vectorAdd [-6 - _forEachIndex, 0, 0]);
        _spawned pushBack _other;
        {
            private _texture = _x;
            private _textureIndex = _forEachIndex;
            {
                private _model = _models select ((_textureIndex + _forEachIndex) % 2);
                [_other, _model, _texture, _x] call mum_intel_props_fnc_setLook;
                private _forward = ([0, 0.2] select (_x == "open")) * _distance;
                [_cam, _other modelToWorld [_distance * 0.25, _forward - _distance * 0.7, _distance * 0.75], _other modelToWorld [0, _forward, 0], 0.7] call propshots_fnc_aim;
                uiSleep 1;
                [[_type, _model, _texture, _x] joinString "_"] call propshots_fnc_shot;
            } forEach ["closed", "open"];
        } forEach _textures;

        if (_hasPages) then {
            [_other, "", "", "open"] call mum_intel_props_fnc_setLook;
            [_other, _long] call mum_intel_props_fnc_setText;
            uiSleep 1.5;
            [_type + "_text"] call propshots_fnc_shot;
        };

        (boundingBoxReal [_other, "Geometry"]) params ["_low", "_high"];
        [_type + " size", abs ((_high select 1) - (_low select 1) - _length) < 0.02, [_low, _high]] call propshots_fnc_check;
        [_type + " action point", _other selectionPosition "action" isNotEqualTo [0, 0, 0], _other selectionPosition "action"] call propshots_fnc_check;
        _other animateSource ["open", 0, true];
        uiSleep 0.3;
        _other animateSource ["open", 1];
        uiSleep 3;
        [_type + " opens", _other animationSourcePhase "open" > 0.99, _other animationSourcePhase "open"] call propshots_fnc_check;
    } forEach [
        ["notepad",   ["spiral", "glued"],        ["olive", "sand", "worn"],     0.40, true,  0.148],
        ["letter",    ["pointed", "straight"],    ["white", "kraft", "airmail"], 0.50, true,  0.114],
        ["note",      ["folded", "torn"],         ["squared", "plain", "blood"], 0.45, true,  0.105],
        ["clipboard", ["board", "box"],           ["brown", "olive", "black"],   0.85, true,  0.322],
        ["recorder",  ["dictaphone", "cassette"], ["black", "silver", "worn"],   0.45, false, 0.118],
        ["cassette",  ["compact", "micro"],       ["white", "red", "worn"],      0.28, false, 0.070],
        ["ledger",    ["bound", "wide"],          ["green", "red", "worn"],      0.75, true,  0.290],
        ["logbook",   ["radio", "vehicle"],       ["olive", "grey", "worn"],     0.55, true,  0.212],
        ["photo",     ["print", "instant"],       ["vehicle", "building", "meeting"], 0.27, true, 0.089],
        ["idcard",    ["booklet", "card"],        ["green", "red", "worn"],      0.28, true,  0.106],
        ["pager",     ["text", "numeric"],        ["black", "grey", "worn"],     0.18, true,  0.050],
        ["phone",     ["heavy", "slim"],          ["black", "grey", "worn"],     0.36, true,  0.168]
    ];

    // random looks: 24 new props must show every choice, and each a valid one
    private _looks = [];
    for "_i" from 0 to 23 do {
        _looks pushBack ([[(_i % 6) * 0.45 - 1.1, 2 + floor (_i / 6) * 0.35, 0], []] call _fnc_create);
    };
    uiSleep 1;
    {
        _x params ["_variable", "_choices"];
        private _found = _looks apply { _x getVariable [_variable, "unset"] };
        _found = _found arrayIntersect _found;
        [_variable, _found isNotEqualTo [] && { count _found == count _choices } && { (_found - _choices) isEqualTo [] }, _found] call propshots_fnc_check;
    } forEach [
        ["mum_intel_props_model",   ["strap", "elastic"]],
        ["mum_intel_props_texture", ["brown", "black", "blood"]],
        ["mum_intel_props_state",   ["closed", "open"]]
    ];
    [_cam, _origin vectorAdd [0, 0.6, 1.9], _origin vectorAdd [0, 2.5, 0], 0.9] call propshots_fnc_aim;
    uiSleep 1;
    ["journal_random"] call propshots_fnc_shot;

    // the intel action opens the journal, closes it when aborted, and leaves it open once found
    [_prop, "Test title", "Test content"] call mum_intel_fnc_createIntel;
    uiSleep 0.5;
    private _id = "mum_intel_1";     // the note above is mum_intel_0
    [_prop, player, [_id, "Examine", "BODY", 8]] call mum_intel_fnc_action_statement;
    uiSleep 3;
    ["examining opens it", _prop animationSourcePhase "open" > 0.9, _prop animationSourcePhase "open"] call propshots_fnc_check;
    closeDialog 0;
    uiSleep 3;
    ["aborting closes it", _prop animationSourcePhase "open" < 0.1, _prop animationSourcePhase "open"] call propshots_fnc_check;
    ["aborted intel is not found", !([player, _id] call mum_intel_fnc_hasBeenFoundByUnit)] call propshots_fnc_check;

    // somebody else examines it as well: it only closes after both have stopped
    private _somebody = (createGroup [civilian, true]) createUnit ["C_man_1", _prop modelToWorld [0, 1.5, 0], [], 0, "CAN_COLLIDE"];
    _spawned pushBack _somebody;
    [_prop, _somebody, "start"] call mum_intel_fnc_action_animate;
    [_prop, player, [_id, "Examine", "BODY", 8]] call mum_intel_fnc_action_statement;
    uiSleep 3;
    closeDialog 0;
    uiSleep 3;
    ["stays open for the other one", _prop animationSourcePhase "open" > 0.9, _prop animationSourcePhase "open"] call propshots_fnc_check;
    [_prop, _somebody, "stop"] call mum_intel_fnc_action_animate;
    uiSleep 3;
    ["closes after the last one", _prop animationSourcePhase "open" < 0.1, _prop animationSourcePhase "open"] call propshots_fnc_check;

    // examined again while it still closes: it doesn't stay open
    [_prop, player, "start"] call mum_intel_fnc_action_animate;
    uiSleep 3;
    [_prop, player, "stop"] call mum_intel_fnc_action_animate;
    uiSleep 0.4;
    [_prop, player, "start"] call mum_intel_fnc_action_animate;
    uiSleep 1;
    [_prop, player, "stop"] call mum_intel_fnc_action_animate;
    uiSleep 3;
    ["closes after a second look", _prop animationSourcePhase "open" < 0.1, _prop animationSourcePhase "open"] call propshots_fnc_check;

    [_prop, player, [_id, "Examine", "BODY", 3]] call mum_intel_fnc_action_statement;
    uiSleep 6;
    ["found intel", [player, _id] call mum_intel_fnc_hasBeenFoundByUnit] call propshots_fnc_check;
    ["stays open once found", _prop animationSourcePhase "open" > 0.9, _prop animationSourcePhase "open"] call propshots_fnc_check;

    // the photo module: a custom image comes onto the prop and survives a new look, the note goes on its back
    private _photo = createVehicle ["mum_intel_props_photo", [0, 0, 0], [], 0, "CAN_COLLIDE"];
    _photo setPosATL (_origin vectorAdd [-3, 2, 0]);
    _spawned pushBack _photo;
    uiSleep 0.5;
    [_photo, "print", "vehicle", "closed"] call mum_intel_props_fnc_setLook;
    private _logic = (createGroup sideLogic) createUnit ["Logic", [0, 0, 0], [], 0, "NONE"];
    {
        _logic setVariable ["mum_intel_" + (_x select 0), _x select 1];
    } forEach [
        ["intel_desc", "Desc"], ["intel_photoSelector", "CUSTOM"], ["intel_photoCustom", "zrn\mum\addons\intel_props\data\photo_meeting_co.paa"],
        ["intel_backside", "At the Old Mill"], ["intelTitle", "Photo"], ["intelGroup", "Test"], ["removeObject", false], ["actionTitle", "Look"],
        ["actionDuration", 5], ["actionSound", "BODY"], ["shareWith", "DEFAULT"]
    ];
    [_logic, [_photo], true] call mum_intel_fnc_module_intelItem_photo;
    [_photo, "", "building"] call mum_intel_props_fnc_setLook;
    uiSleep 1;
    (getObjectTextures _photo) params ["_picture", "", "_back"];
    ["the module's image is on the photo", "photo_meeting_co" in toLower _picture, _picture] call propshots_fnc_check;
    ["the module's note is on its back", "At the Old Mill" in _back, _back] call propshots_fnc_check;
    [_photo, ""] call mum_intel_props_fnc_setPicture;
    uiSleep 0.5;
    ["without it, the picture of the look is back", "photo_building_co" in toLower (getObjectTextures _photo select 0), getObjectTextures _photo select 0] call propshots_fnc_check;
    deleteVehicle _logic;

    _cam cameraEffect ["terminate", "back"];
    camDestroy _cam;
    { deleteVehicle _x } forEach _spawned;

    ["done", "true"] call propshots_fnc_log;
    // flag for init3DEN.sqf: the editor quits the game once the preview has ended
    uiNamespace setVariable ["propshots_done", true];
    endMission "END1";
    uiSleep 10;
    forceEnd;
};
