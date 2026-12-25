class Extended_PreInit_EventHandlers {
    class ADDON {
        init = QUOTE(call COMPILE_FILE(XEH\XEH_preInit));
    };
};

class Extended_InitPost_EventHandlers {
    class GVAR(base) {
        class ADDON {
            init = QUOTE(call FUNC(initProp));
        };
    };
};
