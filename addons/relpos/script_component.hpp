#define COMPONENT relpos
#define COMPONENT_BEAUTIFIED Relative Positions


#include "\zrn\mum\addons\main\script_mod.hpp"
#include "\zrn\mum\addons\main\script_macros.hpp"

// 10 cm sphere that marks a point
#define MARKER_CLASS "Sign_Sphere10cm_F"

#define IDC_SEARCH 1001
#define IDC_RESULTS 1002
#define IDC_ADD 1003
#define IDC_CLASSES 1004
#define IDC_PASTE 1005
#define IDC_REMOVE 1006
#define IDC_CLEAR 1007
#define IDC_TITLE 1101
#define IDC_CLASSNAME 1102
#define IDC_ENTRY 1103
#define IDC_OBJECT 1104
#define IDC_POINTS 1105
#define IDC_NEWPOINT 1106
#define IDC_DELPOINT 1107
#define IDC_STEP 1108
#define IDC_ANGLE 1109
#define IDC_FORMAT 1110
#define IDC_PREVIEW 1111
#define IDC_PREVIOUS 1112
#define IDC_NEXT 1113
#define IDC_COPY 1114
#define IDC_CLOSE 1115
#define IDC_STATUS 1116
#define IDC_MODE 1117
// x, y, z, pitch, roll, yaw: + 0 to 5
#define IDC_VALUE 1200
#define IDC_MINUS 1210
#define IDC_PLUS 1220
#define IDC_LABEL 1230
// names of the axes in the scene: + 0 to 2
#define IDC_AXIS 1240

// panel widths in grid units
#define LEFT_W 62
#define RIGHT_W 74
#define GRID_X (pixelW * pixelGrid * 0.5)
#define GRID_Y (pixelH * pixelGrid * 0.5)

#define TOOL_DISPLAY (uiNamespace getVariable [QGVAR(display), displayNull])

// handles of the active position: length in m, grows with the distance of the camera
#define AXES [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
#define AXIS_LENGTH ((GVAR(view) select 0) * 0.12)
#define RING_RADIUS ((GVAR(view) select 0) * 0.16)
#define RING_STEP 10
