#include "..\script_component.hpp"

/*
* Author: Zorn
* Lists the objects whose name or classname contains the search text.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_search
*
* Public: No
*/

private _list = TOOL_DISPLAY displayCtrl IDC_RESULTS;
lbClear _list;

private _text = toLower ctrlText (TOOL_DISPLAY displayCtrl IDC_SEARCH);
if (count _text < 3) exitWith {};

// once per game: takes a moment with many mods
if (isNil { uiNamespace getVariable QGVAR(index) }) then {
    uiNamespace setVariable [QGVAR(index), ("getNumber (_x >> 'scope') > 0 && { getText (_x >> 'model') != '' }" configClasses (configFile >> "CfgVehicles")) apply {
        private _name = getText (_x >> "displayName");
        [toLower (_name + " " + configName _x), configName _x, _name]
    }];
};

{
    _x params ["", "_class", "_name"];
    private _row = _list lbAdd format ["%1 (%2)", _name, _class];
    _list lbSetData [_row, _class];
    _list lbSetTooltip [_row, _class];
} forEach (((uiNamespace getVariable QGVAR(index)) select { _text in (_x select 0) }) select [0, 200]);
