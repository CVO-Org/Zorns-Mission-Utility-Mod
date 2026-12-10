#include "../../script_component.hpp"

/*
* Author: Zorn
* Function to check the conditions and enables/disables Request Button
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_csc_fnc_ui_request_update_canRequest
*
* Public: No
*/


private _display = findDisplay MUM_IDD_CSC_REQUEST;

private _curTotal = _display getVariable [QGVAR(totalCrates), 0];
private _maxCrates = _display getVariable [QGVAR(maxCrates), 3];

private _curSelIndex = lbCurSel MUM_IDC_CSC_Delivery_ListBox;

private _availableDeliveryModes = _display getVariable QGVAR(deliveryModes);

if (_availableDeliveryModes isEqualTo []) exitWith {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, false];
        ctrlSetText [MUM_IDC_CSC_Status, "No delivery mode available."];
};

if (_curSelIndex isEqualTo -1) exitWith {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, false];
        ctrlSetText [MUM_IDC_CSC_Status, "No delivery mode selected."];
};

private _curSel_delivery_mode = _availableDeliveryModes select _curSelIndex;


private _isZeus = _display getVariable "isZeus";
private _isCooldown = _curSel_delivery_mode call FUNC(getCooldown) isEqualType 0;

// Any row selected more often than the remaining amount of a limited crate
private _ctrlList = _display displayCtrl MUM_IDC_CSC_Crates_ListNBox;
private _limitExceeded = false;
for "_row" from 0 to ((lnbSize _ctrlList select 0) - 1) do {
    private _remaining = [_ctrlList lnbData [_row, 0]] call FUNC(getCrateRemaining);
    if (_remaining >= 0 && { _ctrlList lnbValue [_row, 0] > _remaining }) exitWith { _limitExceeded = true; };
};

// Disable OK Button if more Crates are selected then maximum possible
switch (true) do {
    case ( _isCooldown && !_isZeus ): {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, false];
        ctrlSetText [MUM_IDC_CSC_Status, "The selected delivery mode is still on cooldown."];
    };
    case ( _limitExceeded && !_isZeus ): {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, false];
        ctrlSetText [MUM_IDC_CSC_Status, LLSTRING(ui_status_limitExceeded)];
    };
    case ( _curTotal isEqualTo 0 ): {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, false];
        ctrlSetText [MUM_IDC_CSC_Status, "No crates selected."];
    };
    case ( _curTotal >  _maxCrates ): {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, false];
        ctrlSetText [MUM_IDC_CSC_Status, "Too many crates selected."];
    };
    case ( _curTotal <= _maxCrates ): {
        ctrlEnable [MUM_IDC_CSC_ButtonOK, true ];
        ctrlSetText [MUM_IDC_CSC_Status, "Request can be processed."];
    };
};
