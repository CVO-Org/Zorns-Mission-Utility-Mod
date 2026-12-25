    class cassette: Default {
        skeletonName = "mum_intel_props_cassette_skeleton";
        sections[] = {"camo"};
        class Animations {
            class lid_a_0 {
                type = "rotation";
                source = "open";
                selection = "lid_a";
                begin = "lid_a_axis";
                end = "lid_a_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = -3.37288;
            };
            class lid_b_0 {
                type = "rotation";
                source = "open";
                selection = "lid_b";
                begin = "lid_b_axis";
                end = "lid_b_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = -3.43299;
            };
            class base_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "base_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class lid_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "lid_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class base_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "base_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class lid_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "lid_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
