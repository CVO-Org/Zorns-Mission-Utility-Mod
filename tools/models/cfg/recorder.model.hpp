    class recorder: Default {
        skeletonName = "mum_intel_props_recorder_skeleton";
        sections[] = {"camo"};
        class Animations {
            class door_a_0 {
                type = "rotation";
                source = "open";
                selection = "door_a";
                begin = "door_a_axis";
                end = "door_a_axis_end";
                memory = 1;
                minValue = 0.15;
                maxValue = 1;
                angle0 = 0;
                angle1 = -1.85;
            };
            class eject_a_0 {
                type = "translation";
                source = "open";
                selection = "eject_a";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.12;
                offset0 = 0;
                offset1 = 0.16;
            };
            class eject_a_1 {
                type = "translation";
                source = "open";
                selection = "eject_a";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0.3;
                maxValue = 0.45;
                offset0 = 0;
                offset1 = -0.16;
            };
            class door_b_0 {
                type = "rotation";
                source = "open";
                selection = "door_b";
                begin = "door_b_axis";
                end = "door_b_axis_end";
                memory = 1;
                minValue = 0.15;
                maxValue = 1;
                angle0 = 0;
                angle1 = -1.85;
            };
            class eject_b_0 {
                type = "translation";
                source = "open";
                selection = "eject_b";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.12;
                offset0 = 0;
                offset1 = 0.6;
            };
            class eject_b_1 {
                type = "translation";
                source = "open";
                selection = "eject_b";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0.3;
                maxValue = 0.45;
                offset0 = 0;
                offset1 = -0.6;
            };
            class body_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "body_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class door_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "door_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class eject_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "eject_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class body_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "body_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class door_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "door_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class eject_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "eject_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
