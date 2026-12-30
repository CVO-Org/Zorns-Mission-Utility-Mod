// Eden menu bar > Tools
class ctrlMenuStrip;

class Display3DEN {
    class Controls {
        class MenuStrip: ctrlMenuStrip {
            class Items {
                class Tools {
                    items[] += {QGVAR(open)};
                };
                class GVAR(open) {
                    text = CSTRING(title);
                    action = QUOTE(call FUNC(open));
                    opensNewWindow = 1;
                };
            };
        };
    };
};
