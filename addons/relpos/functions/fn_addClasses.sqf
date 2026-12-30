#include "..\script_component.hpp"

/*
* Author: Zorn
* Adds classnames and paths of models (.p3d) to the list.
* Spaces, lines, commas, quotes and brackets separate them.
*
* Arguments:
* 0: Text with classnames <STRING>
*
* Return Value:
* None
*
* Example:
* ["[""C_Van_01_fuel_F"", ""B_Truck_01_fuel_F""]"] call mum_relpos_fnc_addClasses
*
* Public: No
*/

params ["_text"];

private _classes = GVAR(session) get "classes";
private _wasEmpty = _classes isEqualTo [];
private _count = count _classes;
private _unknown = [];
{
    private _name = _x select 0 select 0;
    if (".p3d" in toLower _name) then {
        private _model = [_name] call FUNC(getModelPath);
        [_unknown, _classes] select (fileExists _model) pushBackUnique _model;
    } else {
        private _config = configFile >> "CfgVehicles" >> _name;
        if (isClass _config) then { _classes pushBackUnique configName _config } else { _unknown pushBackUnique _name };
    };
} forEach (_text regexFind ["[^\s,;:=""'\[\]{}()]+/g"]);

if (_wasEmpty) then { [0] call FUNC(showClass) } else { call FUNC(refresh) };

// a clipboard full of prose must not fill the screen
(TOOL_DISPLAY displayCtrl IDC_STATUS) ctrlSetText format [
    LLSTRING(added), count _classes - _count, count _unknown, (_unknown select [0, 5]) joinString ", "
];
