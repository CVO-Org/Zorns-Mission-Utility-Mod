#include "..\script_component.hpp"

/*
* Author: Zorn
* Copies the entries of all saved classes of the list.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_copyAll
*
* Public: No
*/

private _saved = GVAR(session) get "saved";
private _classes = (GVAR(session) get "classes") select { ([_x] call FUNC(getKey)) in _saved };
private _text = [_classes] call FUNC(format);

private _status = TOOL_DISPLAY displayCtrl IDC_STATUS;
if (_text isEqualTo "") exitWith { _status ctrlSetText LLSTRING(nothingSaved) };

copyToClipboard _text;
private _points = GVAR(session) get "points";
private _keys = _classes apply { [_x] call FUNC(getKey) };
_status ctrlSetText format [LLSTRING(copied), { (_points getOrDefault [_x, []]) isNotEqualTo [] } count (_keys arrayIntersect _keys)];
