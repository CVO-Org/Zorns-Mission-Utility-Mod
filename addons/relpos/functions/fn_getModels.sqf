#include "..\script_component.hpp"

/*
* Author: Zorn
* Which classes use which model, for all of CfgVehicles.
*
* Arguments:
* None
*
* Return Value:
* model path: [classes] <HASHMAP>
*
* Example:
* (call mum_relpos_fnc_getModels) get "a3\soft_f_gamma\van_01\van_01_fuel_f.p3d"
*
* Public: No
*/

// once per game: takes a moment with many mods
private _models = uiNamespace getVariable QGVAR(models);
if (isNil "_models") then {
    _models = createHashMap;
    {
        private _model = [getText (_x >> "model")] call FUNC(getModelPath);
        if (_model isNotEqualTo "") then { (_models getOrDefault [_model, [], true]) pushBack configName _x };
    } forEach ("true" configClasses (configFile >> "CfgVehicles"));
    uiNamespace setVariable [QGVAR(models), _models];
};
_models
