class ctrlStatic;
class ctrlStaticBackground;
class ctrlStaticMulti;
class ctrlButton;
class ctrlEdit;
class ctrlEditMulti;
class ctrlListbox;
class ctrlCombo;

#define L_X(N) QUOTE(safeZoneX + (N) * GRID_X)
#define R_X(N) QUOTE(safeZoneX + safeZoneW - (RIGHT_W - (N)) * GRID_X)
#define P_Y(N) QUOTE(safeZoneY + (N) * GRID_Y)
#define P_W(N) QUOTE((N) * GRID_X)
#define P_H(N) QUOTE((N) * GRID_Y)

// one line: label, minus, value, plus
#define AXIS_ROW(NAME,INDEX,ROW,LABEL)\
class DOUBLES(label,NAME): ctrlStatic {\
    idc = __EVAL(IDC_LABEL + INDEX);\
    text = LABEL;\
    x = R_X(2); y = P_Y(ROW); w = P_W(20); h = P_H(5);\
};\
class DOUBLES(minus,NAME): ctrlButton {\
    idc = __EVAL(IDC_MINUS + INDEX);\
    text = "-";\
    x = R_X(23); y = P_Y(ROW); w = P_W(10); h = P_H(5);\
};\
class DOUBLES(value,NAME): ctrlEdit {\
    idc = __EVAL(IDC_VALUE + INDEX);\
    x = R_X(34); y = P_Y(ROW); w = P_W(27); h = P_H(5);\
};\
class DOUBLES(plus,NAME): ctrlButton {\
    idc = __EVAL(IDC_PLUS + INDEX);\
    text = "+";\
    x = R_X(62); y = P_Y(ROW); w = P_W(10); h = P_H(5);\
}

class GVAR(display) {
    idd = -1;
    movingEnable = 0;
    enableSimulation = 1;
    onLoad = QUOTE(call FUNC(onLoad));
    onUnload = QUOTE(call FUNC(onUnload));

    class ControlsBackground {
        class leftPanel: ctrlStaticBackground {
            x = L_X(0); y = "safeZoneY"; w = P_W(LEFT_W); h = "safeZoneH";
        };
        class rightPanel: ctrlStaticBackground {
            x = R_X(0); y = "safeZoneY"; w = P_W(RIGHT_W); h = "safeZoneH";
        };
    };

    class Controls {
        // left: search and class list
        class searchTitle: ctrlStatic {
            text = CSTRING(search);
            x = L_X(2); y = P_Y(2); w = P_W(58); h = P_H(5);
        };
        class search: ctrlEdit {
            idc = IDC_SEARCH;
            tooltip = CSTRING(searchTip);
            x = L_X(2); y = P_Y(8); w = P_W(58); h = P_H(5);
        };
        class results: ctrlListbox {
            idc = IDC_RESULTS;
            x = L_X(2); y = P_Y(14); w = P_W(58); h = P_H(38);
        };
        class add: ctrlButton {
            idc = IDC_ADD;
            text = CSTRING(add);
            x = L_X(2); y = P_Y(53); w = P_W(58); h = P_H(5);
        };
        class classesTitle: searchTitle {
            text = CSTRING(classes);
            y = P_Y(62);
        };
        class classes: results {
            idc = IDC_CLASSES;
            y = P_Y(68); h = P_H(66);
        };
        class paste: ctrlButton {
            idc = IDC_PASTE;
            text = CSTRING(paste);
            tooltip = CSTRING(pasteTip);
            x = L_X(2); y = P_Y(135); w = P_W(58); h = P_H(5);
        };
        class remove: ctrlButton {
            idc = IDC_REMOVE;
            text = CSTRING(remove);
            x = L_X(2); y = P_Y(141); w = P_W(28); h = P_H(5);
        };
        class clear: remove {
            idc = IDC_CLEAR;
            text = CSTRING(clear);
            x = L_X(32);
        };
        class help: ctrlStaticMulti {
            text = CSTRING(help);
            x = L_X(2); y = P_Y(149); w = P_W(58); h = P_H(38);
        };

        // right: the current class
        class title: ctrlStatic {
            idc = IDC_TITLE;
            x = R_X(2); y = P_Y(2); w = P_W(70); h = P_H(5);
        };
        class classname: title {
            idc = IDC_CLASSNAME;
            y = P_Y(7);
        };
        class entryLabel: ctrlStatic {
            text = CSTRING(entry);
            x = R_X(2); y = P_Y(15); w = P_W(20); h = P_H(5);
        };
        class entry: ctrlEdit {
            idc = IDC_ENTRY;
            tooltip = CSTRING(entryTip);
            x = R_X(23); y = P_Y(15); w = P_W(49); h = P_H(5);
        };
        class objectLabel: entryLabel {
            text = CSTRING(object);
            y = P_Y(21);
        };
        class object: entry {
            idc = IDC_OBJECT;
            tooltip = CSTRING(objectTip);
            y = P_Y(21);
        };
        class modeLabel: entryLabel {
            text = CSTRING(mode);
            y = P_Y(27);
        };
        class mode: ctrlCombo {
            idc = IDC_MODE;
            tooltip = CSTRING(modeTip);
            x = R_X(23); y = P_Y(27); w = P_W(49); h = P_H(5);
        };
        class points: ctrlListbox {
            idc = IDC_POINTS;
            x = R_X(2); y = P_Y(35); w = P_W(48); h = P_H(18);
        };
        class newPoint: ctrlButton {
            idc = IDC_NEWPOINT;
            text = CSTRING(newPoint);
            tooltip = CSTRING(newPointTip);
            x = R_X(51); y = P_Y(35); w = P_W(21); h = P_H(5);
        };
        class delPoint: newPoint {
            idc = IDC_DELPOINT;
            text = CSTRING(delPoint);
            tooltip = "";
            y = P_Y(41);
        };
        class stepLabel: entryLabel {
            text = CSTRING(step);
            y = P_Y(56);
        };
        class step: ctrlCombo {
            idc = IDC_STEP;
            x = R_X(23); y = P_Y(56); w = P_W(49); h = P_H(5);
        };
        AXIS_ROW(x,0,62,"X");
        AXIS_ROW(y,1,68,"Y");
        AXIS_ROW(z,2,74,"Z");
        class angleLabel: entryLabel {
            text = CSTRING(angle);
            y = P_Y(82);
        };
        class angle: step {
            idc = IDC_ANGLE;
            y = P_Y(82);
        };
        AXIS_ROW(pitch,3,88,CSTRING(pitch));
        AXIS_ROW(roll,4,94,CSTRING(roll));
        AXIS_ROW(yaw,5,100,CSTRING(yaw));
        class formatLabel: entryLabel {
            text = CSTRING(format);
            y = P_Y(108);
        };
        class format: step {
            idc = IDC_FORMAT;
            y = P_Y(108);
        };
        class preview: ctrlEditMulti {
            idc = IDC_PREVIEW;
            canModify = 0;
            x = R_X(2); y = P_Y(114); w = P_W(70); h = P_H(38);
        };
        class previous: ctrlButton {
            idc = IDC_PREVIOUS;
            text = CSTRING(previous);
            x = R_X(2); y = P_Y(154); w = P_W(34); h = P_H(6);
        };
        class next: previous {
            idc = IDC_NEXT;
            text = CSTRING(next);
            x = R_X(38);
        };
        class copy: previous {
            idc = IDC_COPY;
            text = CSTRING(copy);
            tooltip = CSTRING(copyTip);
            y = P_Y(161);
        };
        class close: next {
            idc = IDC_CLOSE;
            text = CSTRING(close);
            y = P_Y(161);
        };
        class status: ctrlStaticMulti {
            idc = IDC_STATUS;
            x = R_X(2); y = P_Y(169); w = P_W(70); h = P_H(14);
        };
    };
};
