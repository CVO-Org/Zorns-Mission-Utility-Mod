    class letter: Default {
        skeletonName = "mum_intel_props_letter_skeleton";
        sections[] = {"camo", "pages", "text_1", "text_2"};
        class Animations {
            class flap_a_0 {
                type = "rotation";
                source = "open";
                selection = "flap_a";
                begin = "flap_a_axis";
                end = "flap_a_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.35;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class flap_b_0 {
                type = "rotation";
                source = "open";
                selection = "flap_b";
                begin = "flap_b_axis";
                end = "flap_b_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.35;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class sheet_0 {
                type = "translation";
                source = "open";
                selection = "sheet";
                begin = "slide_axis";
                end = "slide_axis_end";
                memory = 1;
                minValue = 0.3;
                maxValue = 0.65;
                offset0 = 0;
                offset1 = 0.96;
            };
            class sheet_top_0 {
                type = "rotation";
                source = "open";
                selection = "sheet_top";
                begin = "fold_axis";
                end = "fold_axis_end";
                memory = 1;
                minValue = 0.62;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.09;
            };
            class envelope_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "envelope_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class flap_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "flap_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class envelope_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "envelope_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class flap_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "flap_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
