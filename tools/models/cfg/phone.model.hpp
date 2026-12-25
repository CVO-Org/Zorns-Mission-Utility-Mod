    class phone: Default {
        skeletonName = "mum_intel_props_phone_skeleton";
        sections[] = {"camo", "text_1"};
        class Animations {
            class lit_a_0 {
                type = "translation";
                source = "open";
                selection = "lit_a";
                begin = "rise_axis";
                end = "rise_axis_end";
                memory = 1;
                minValue = 0.45;
                maxValue = 0.5;
                offset0 = 0;
                offset1 = 0.22;
            };
            class key_a_0 {
                type = "translation";
                source = "open";
                selection = "key_a";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.2;
                offset0 = 0;
                offset1 = 0.1;
            };
            class key_a_1 {
                type = "translation";
                source = "open";
                selection = "key_a";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0.3;
                maxValue = 0.45;
                offset0 = 0;
                offset1 = -0.1;
            };
            class lit_b_0 {
                type = "translation";
                source = "open";
                selection = "lit_b";
                begin = "rise_axis";
                end = "rise_axis_end";
                memory = 1;
                minValue = 0.45;
                maxValue = 0.5;
                offset0 = 0;
                offset1 = 0.22;
            };
            class key_b_0 {
                type = "translation";
                source = "open";
                selection = "key_b";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.2;
                offset0 = 0;
                offset1 = 0.1;
            };
            class key_b_1 {
                type = "translation";
                source = "open";
                selection = "key_b";
                begin = "press_axis";
                end = "press_axis_end";
                memory = 1;
                minValue = 0.3;
                maxValue = 0.45;
                offset0 = 0;
                offset1 = -0.1;
            };
            class antenna_b_0 {
                type = "translation";
                source = "open";
                selection = "antenna_b";
                begin = "pull_axis";
                end = "pull_axis_end";
                memory = 1;
                minValue = 0.4;
                maxValue = 1;
                offset0 = 0;
                offset1 = 6.2;
            };
            class body_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "body_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class lit_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "lit_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class key_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "key_a";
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
            class lit_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "lit_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class key_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "key_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class antenna_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "antenna_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
