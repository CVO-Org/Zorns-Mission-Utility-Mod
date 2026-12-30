#include "..\script_component.hpp"

/*
* Author: Zorn
* Marks the current entry as done, writes it to the RPT and shows the next one that is not.
* After the last one everything is copied. Per model, all classes with the model are done at once.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_saveNext
*
* Public: No
*/

private _classes = GVAR(session) get "classes";
private _index = GVAR(session) get "index";
private _class = _classes param [_index, ""];
if (_class isEqualTo "") exitWith {};

private _saved = GVAR(session) get "saved";
_saved pushBackUnique ([_class] call FUNC(getKey));

// line by line: long lines are cut off in the RPT
{
    diag_log text _x;
} forEach ([format ["[MUM][relpos] saved: %1", _class]] + (([[_class]] call FUNC(format)) splitString endl));

// the next open one, then those that were left out before
private _open = [];
{
    if !(([_x] call FUNC(getKey)) in _saved) then { _open pushBack _forEachIndex };
} forEach _classes;
private _later = _open select { _x > _index };

if (_open isNotEqualTo []) then {
    [(_later + _open) select 0] call FUNC(showClass);
} else {
    call FUNC(refresh);
    call FUNC(copyAll);
};
