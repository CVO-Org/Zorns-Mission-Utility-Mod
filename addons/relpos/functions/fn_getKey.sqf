#include "..\script_component.hpp"

/*
* Author: Zorn
* What the positions of a list entry are stored under: its class, or its model when they are set per model.
*
* Arguments:
* 0: Entry of the list: a class or the path of a model <STRING>
*
* Return Value:
* Class or path of a model <STRING>
*
* Example:
* ["C_Van_01_fuel_F"] call mum_relpos_fnc_getKey
*
* Public: No
*/

params ["_entry"];

if (_entry isEqualTo "" || { ".p3d" in _entry } || { (GVAR(session) get "mode") isEqualTo 0 }) exitWith { _entry };

private _model = [getText (configFile >> "CfgVehicles" >> _entry >> "model")] call FUNC(getModelPath);
[_model, _entry] select (_model isEqualTo "")
