    class logbook: Default {
        skeletonName = "mum_intel_props_logbook_skeleton";
        sections[] = {"camo", "pages", "text_1", "text_2"};
        class Animations {
            class cover_a_0 {
                type = "rotation";
                source = "open";
                selection = "cover_a";
                begin = "cover_a_axis";
                end = "cover_a_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.7;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class spine_a_0 {
                type = "rotation";
                source = "open";
                selection = "spine_a";
                begin = "spine_a_axis";
                end = "spine_a_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.85;
                angle0 = 0;
                angle1 = 1.5708;
            };
            class leaf_a_0 {
                type = "rotation";
                source = "open";
                selection = "leaf_a";
                begin = "leaf_a_axis";
                end = "leaf_a_axis_end";
                memory = 1;
                minValue = 0.2;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class cover_b_0 {
                type = "rotation";
                source = "open";
                selection = "cover_b";
                begin = "cover_b_axis";
                end = "cover_b_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.7;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class spine_b_0 {
                type = "rotation";
                source = "open";
                selection = "spine_b";
                begin = "spine_b_axis";
                end = "spine_b_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.85;
                angle0 = 0;
                angle1 = 1.5708;
            };
            class leaf_b_0 {
                type = "rotation";
                source = "open";
                selection = "leaf_b";
                begin = "leaf_b_axis";
                end = "leaf_b_axis_end";
                memory = 1;
                minValue = 0.2;
                maxValue = 1;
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
            class spine_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "spine_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class leaf_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "leaf_a";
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
            class cover_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "cover_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class spine_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "spine_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class leaf_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "leaf_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
