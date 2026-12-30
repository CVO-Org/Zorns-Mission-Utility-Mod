#include "..\script_component.hpp"

/*
* Author: Zorn
* Puts a class of the list into the scene.
*
* Arguments:
* 0: Index in the list <NUMBER>
*
* Return Value:
* None
*
* Example:
* [0] call mum_relpos_fnc_showClass
*
* Public: No
*/

params ["_index"];

GVAR(session) set ["index", _index];
GVAR(active) = 0;
deleteVehicle GVAR(target);
GVAR(target) = objNull;

private _class = (GVAR(session) get "classes") param [_index, ""];
// a model is shown with a class that uses it: textured, and facing the way the class does.
// As a simple object some models are turned by 180 degrees.
private _model = "";
if (".p3d" in _class) then {
    _model = _class;
    private _users = ((call FUNC(getModels)) getOrDefault [_model, []]) apply {
        [getNumber (configFile >> "CfgVehicles" >> _x >> "scope"), _x]
    };
    _users sort false;
    (_users param [0, [0, ""]]) params ["_scope", "_user"];
    _class = ["", _user] select (_scope > 0);
};

if (_class isNotEqualTo "" || _model isNotEqualTo "") then {
    // facing north and upright: model space and world space have the same axes
    GVAR(target) = if (_class isEqualTo "") then {
        createSimpleObject [_model, GVAR(scene), true]
    } else {
        createVehicle [_class, ASLToAGL GVAR(scene), [], 0, "CAN_COLLIDE"]
    };
    GVAR(target) enableSimulation false;
    GVAR(target) allowDamage false;
    GVAR(target) setVectorDirAndUp [[0, 1, 0], [0, 0, 1]];
    GVAR(target) setPosWorld GVAR(scene);

    (boundingBoxReal GVAR(target)) params ["_min", "_max"];
    GVAR(view) set [0, ((_min vectorDistance _max) * 0.9) max 1];
    GVAR(view) set [3, (_min vectorAdd _max) vectorMultiply 0.5];
};

(TOOL_DISPLAY displayCtrl IDC_STATUS) ctrlSetText "";
call FUNC(updateCamera);
call FUNC(refresh);
