#include "..\script_component.hpp"

/*
* Author: Zorn
* One spelling for the path of a model: lower case, no backslash in front, with extension. The same as in getModelInfo.
*
* Arguments:
* 0: Path <STRING>
*
* Return Value:
* Path <STRING>
*
* Example:
* ["\A3\Soft_F_Gamma\Van_01\Van_01_fuel_F"] call mum_relpos_fnc_getModelPath
*
* Public: No
*/

params ["_path"];

if (_path isEqualTo "") exitWith { "" };
_path = toLower _path;
if (_path select [0, 1] isEqualTo "\") then { _path = _path select [1] };
if (_path select [count _path - 4] isNotEqualTo ".p3d") then { _path = _path + ".p3d" };
_path
