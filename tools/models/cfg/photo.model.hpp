    class photo: Default {
        skeletonName = "mum_intel_props_photo_skeleton";
        sections[] = {"picture", "camo", "text_1"};
        class Animations {
            class lift_a_0 {
                type = "translation";
                source = "open";
                selection = "lift_a";
                begin = "lift_axis";
                end = "lift_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.35;
                offset0 = 0;
                offset1 = 5;
            };
            class lift_a_1 {
                type = "translation";
                source = "open";
                selection = "lift_a";
                begin = "lift_axis";
                end = "lift_axis_end";
                memory = 1;
                minValue = 0.65;
                maxValue = 1;
                offset0 = 0;
                offset1 = -5;
            };
            class card_a_0 {
                type = "rotation";
                source = "open";
                selection = "card_a";
                begin = "card_a_axis";
                end = "card_a_axis_end";
                memory = 1;
                minValue = 0.15;
                maxValue = 0.85;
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
                offset1 = 6;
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
                offset1 = -6;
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
            class card_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "card_a";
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
