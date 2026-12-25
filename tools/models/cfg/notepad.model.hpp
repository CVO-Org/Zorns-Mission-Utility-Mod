    class notepad: Default {
        skeletonName = "mum_intel_props_notepad_skeleton";
        sections[] = {"camo", "pages", "text_1", "drawing"};
        class Animations {
            class cover_a_0 {
                type = "rotation";
                source = "open";
                selection = "cover_a";
                begin = "spiral_axis";
                end = "spiral_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class cover_b_0 {
                type = "rotation";
                source = "open";
                selection = "cover_b";
                begin = "tape_axis";
                end = "tape_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.19;
            };
            class cover_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "cover_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class spiral_hide {
                type = "hide";
                source = "hide_a";
                selection = "spiral";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class cover_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "cover_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class tape_hide {
                type = "hide";
                source = "hide_b";
                selection = "tape";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
