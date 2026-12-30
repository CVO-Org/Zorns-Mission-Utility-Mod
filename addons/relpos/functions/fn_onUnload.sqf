#include "..\script_component.hpp"

/*
* Author: Zorn
* Removes the scene and gives the camera back.
*
* Arguments:
* None
*
* Return Value:
* None
*
* Example:
* call mum_relpos_fnc_onUnload
*
* Public: No
*/

removeMissionEventHandler ["Draw3D", GVAR(drawHandler)];
deleteVehicle GVAR(helpers);
deleteVehicle GVAR(target);
deleteVehicle GVAR(light);

if (is3DEN) then {
    get3DENCamera cameraEffect ["internal", "back"];
    ["ShowInterface", true] call BIS_fnc_3DENInterface;
    GVAR(visionMode) call BIS_fnc_3DENVisionMode;
} else {
    GVAR(camera) cameraEffect ["terminate", "back"];
};
camDestroy GVAR(camera);
