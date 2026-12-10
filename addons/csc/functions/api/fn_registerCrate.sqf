#include "..\..\script_component.hpp"

/*
* Author: Zorn
* Registers a crate configuration to the CSC framework.
* Validates the crate ID, merges with base configuration, separates items and backpacks.
*
* Arguments:
* 0: _inputData - Crate configuration hashmap with id, displayName, description, box_class, items, backpacks, limit, etc. <HASHMAP>
*                  "limit": how many of this crate can be requested per mission, 0 = unlimited <NUMBER> (default: 0)
* 1: _overwrite - Replace an already registered entry with the same ID instead of rejecting it <BOOL> (default: false)
*
* Return Value:
* Boolean - true on successful registration, false on validation failure <BOOL>
*
* Example:
* [crateConfigHashMap] call mum_csc_fnc_registerCrate
*
* Public: Yes
*/

if (!isServer) exitWith {};

params [
    ["_inputData", nil,   [createHashMap] ],
    ["_overwrite", false, [true]          ]
];

if (isNil "_inputData") exitWith { false };

// Validate ID
private _id = (_inputData getOrDefault ["id", ""]);

// Autogenerate ID for crates - It is assumed that most users will use #ALL to make all crates accessible
if (_id isEqualTo "") then { _id = [QADDON,"crate", count GVAR(crates) ] joinString "_"; };
if !(_id isEqualType "")  exitWith { ["CRATE ID must be a string"]            call BIS_fnc_error; ERROR("CRATE ID must be a string"); };
_id = toLowerANSI _id;
if  (_id isEqualTo "")    exitWith { ["CRATE ID cannot be empty"]             call BIS_fnc_error; ERROR("CRATE ID cannot be empty"); };
if  (_id in GVAR(crates) && { !_overwrite }) exitWith { ["CRATE ID: %1 already registered", _id] call BIS_fnc_error; ERROR_1("CRATE ID: %1 already registered",_id); };
if  (_id in GVAR(crates)) then { WARNING_1("CRATE ID: %1 already registered - overwriting",_id); };
_inputData set ["id", _id];

// Get Default Data
private _data = + GVAR(base_crate);

_data merge [_inputData, true];

// Validate Data

private _displayName = _data get "displayName";
if !(_displayName isEqualType "") then { _data set ["displayName", str _displayName]; };

// Limit: amount of this crate that can be requested per mission. 0 or less = unlimited.
private _limit = _data getOrDefault ["limit", 0];
if !(_limit isEqualType 0) then { WARNING_2("CRATE ID: %1 - limit must be a number, got %2 - set to unlimited",_id,_limit); _limit = 0; };
_data set ["limit", floor (_limit max 0)];


// Seperate Items and Backpacks
private _items = [];
private _backpacks = [];
{
    if !(_x isEqualTypeArray ["",0]) then { continue };

    if ( getNumber (configFile >> "CfgVehicles" >> _x#0 >> "isBackpack") isEqualTo 1 ) then {
        _backpacks pushBack _x;
    } else {
        _items pushBack _x;
    };

} forEach (_data get "items");

// Handle Items from synced crate, as they are already propperly filtered
if !(_data isNil "synced_items"    ) then { _items     append (_data deleteAt "synced_items"    ) };
if !(_data isNil "synced_backpacks") then { _backpacks append (_data deleteAt "synced_backpacks") };

_data set ["items", _items];
_data set ["backpacks", _backpacks];

// Store Data
[QGVAR(EH_setData), [QGVAR(crates), _id, _data], [QGVAR(crates), _id] joinString ":"] call CBA_fnc_globalEventJIP; // fixed JIP ID, so an overwrite replaces the previous JIP entry

true
