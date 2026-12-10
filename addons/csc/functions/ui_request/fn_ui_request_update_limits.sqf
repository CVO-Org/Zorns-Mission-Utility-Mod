#include "../../script_component.hpp"

/*
* Author: Zorn
* Updates the crate list rows of limited crates: shows the remaining amount and greys out crates without any left.
* Unlimited crates keep their plain display name. Zeus ignores limits, so rows are not greyed out for Zeus.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_csc_fnc_ui_request_update_limits
*
* Public: No
*/

private _display = findDisplay MUM_IDD_CSC_REQUEST;
private _ctrlList = _display displayCtrl MUM_IDC_CSC_Crates_ListNBox;
private _isZeus = _display getVariable ["isZeus", false];

for "_row" from 0 to ((lnbSize _ctrlList select 0) - 1) do {
    private _id = _ctrlList lnbData [_row, 0];
    private _name = GVAR(crates) getOrDefault [_id, createHashMap] getOrDefault ["displayName", "EMPTY"];
    private _remaining = [_id] call FUNC(getCrateRemaining);

    private _text = switch (true) do {
        case (_remaining < 0): { _name };
        case (_remaining == 0): { format [LLSTRING(ui_crateNoneLeft), _name] };
        default { format [LLSTRING(ui_crateRemaining), _name, _remaining] };
    };
    _ctrlList lnbSetText [[_row, 0], _text];

    private _color = [[1, 1, 1, 1], [0.5, 0.5, 0.5, 1]] select (_remaining == 0 && { !_isZeus });
    _ctrlList lnbSetColor [[_row, 0], _color];
    _ctrlList lnbSetColor [[_row, 1], _color];
};
