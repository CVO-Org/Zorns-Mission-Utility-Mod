#include "../../script_component.hpp"

/*
* Author: Zorn
* Function to check the conditions and update the Arrows (Enable/Disable)
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_csc_fnc_ui_request_update_arrows
*
* Public: No
*/


private _display = findDisplay MUM_IDD_CSC_REQUEST;

private _ctrlList = _display displayCtrl  MUM_IDC_CSC_Crates_ListNBox;

private _curRow = lnbCurSelRow _ctrlList;

// Refresh remaining amounts of limited crates - the usage might have changed since the dialog was opened
call FUNC(ui_request_update_limits);

// Selected row reached the remaining amount of a limited crate - Zeus ignores limits
private _rowLimitReached = false;

if (_curRow != -1) then {
    private _value = _ctrlList lnbValue [_curRow, 0];

    private _remaining = [_ctrlList lnbData [_curRow, 0]] call FUNC(getCrateRemaining);
    _rowLimitReached = _remaining >= 0 && { _value >= _remaining } && { !(_display getVariable ["isZeus", false]) };

    switch (true) do {
        case (_value <= 0): { ctrlEnable [MUM_IDC_CSC_Crates_ListNBox_arrowMinus, false]; };
        case (_value >  0): { ctrlEnable [MUM_IDC_CSC_Crates_ListNBox_arrowMinus, true ]; };
    };
};


private _curTotal = _display getVariable [QGVAR(totalCrates), 0];
private _maxCrates = _display getVariable [QGVAR(maxCrates), 3];

switch (true) do {
    case (_rowLimitReached):        { ctrlEnable [MUM_IDC_CSC_Crates_ListNBox_arrowPlus, false]; };
    case (_curTotal >= _maxCrates): { ctrlEnable [MUM_IDC_CSC_Crates_ListNBox_arrowPlus, false]; };
    case (_curTotal <  _maxCrates): { ctrlEnable [MUM_IDC_CSC_Crates_ListNBox_arrowPlus, true ]; };
};

ctrlSetText [MUM_IDC_CSC_Crates_Subtitle_Text, format ["Custom Supply Crates [ %1 / %2 ]", _curTotal, _maxCrates ]];

call FUNC(ui_request_update_canRequest);
