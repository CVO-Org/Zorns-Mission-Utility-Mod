    class idcard: Default {
        skeletonName = "mum_intel_props_idcard_skeleton";
        sections[] = {"picture", "camo", "text_1"};
        class Animations {
            class cover_a_0 {
                type = "rotation";
                source = "open";
                selection = "cover_a";
                begin = "cover_axis";
                end = "cover_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class lift_b_0 {
                type = "translation";
                source = "open";
                selection = "lift_b";
                begin = "lift_axis";
                end = "lift_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.35;
                offset0 = 0;
                offset1 = 4.3;
            };
            class lift_b_1 {
                type = "translation";
                source = "open";
                selection = "lift_b";
                begin = "lift_axis";
                end = "lift_axis_end";
                memory = 1;
                minValue = 0.65;
                maxValue = 1;
                offset0 = 0;
                offset1 = -4.3;
            };
            class card_b_0 {
                type = "rotation";
                source = "open";
                selection = "card_b";
                begin = "card_b_axis";
                end = "card_b_axis_end";
                memory = 1;
                minValue = 0.15;
                maxValue = 0.85;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class base_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "base_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class cover_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "cover_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class card_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "card_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
