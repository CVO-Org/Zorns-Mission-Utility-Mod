#include "..\script_component.hpp"

/*
* Author: Zorn
* The classes that need an entry so that everything with a model has it: those that bring in the model,
* and those that inherit it but have their own value of the entry.
*
* Arguments:
* 0: Path of a model <STRING>
* 1: Config entry <STRING>
*
* Return Value:
* Classes <ARRAY>
*
* Example:
* ["a3\soft_f_gamma\van_01\van_01_fuel_f.p3d", "ace_refuel_hooks"] call mum_relpos_fnc_getModelClasses
*
* Public: No
*/

params ["_model", "_entry"];

private _all = (call FUNC(getModels)) getOrDefault [_model, []];
_all select {
    private _config = configFile >> "CfgVehicles" >> _x;
    !(configName inheritsFrom _config in _all)
    || { (configProperties [_config, format ["configName _x == '%1'", _entry], false]) isNotEqualTo [] }
}
