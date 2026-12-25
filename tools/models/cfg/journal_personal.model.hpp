    class journal_personal: Default {
        skeletonName = "mum_intel_props_journal_personal_skeleton";
        sections[] = {"camo", "pages", "text_left", "text_right", "drawing"};
        class Animations {
            class strap {
                type = "rotation";
                source = "open";
                selection = "strap";
                begin = "strap_axis";
                end = "strap_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.3;
                angle0 = 0;
                angle1 = -3.14159;
            };
            class strap_side {
                type = "rotation";
                source = "open";
                selection = "strap_side";
                begin = "strap_side_axis";
                end = "strap_side_axis_end";
                memory = 1;
                minValue = 0.05;
                maxValue = 0.3;
                angle0 = 0;
                angle1 = -1.5708;
            };
            class band {
                type = "translation";
                source = "open";
                selection = "band";
                begin = "band_axis";
                end = "band_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 0.15;
                offset0 = 0;
                offset1 = 1;
            };
            class cover_a {
                type = "rotation";
                source = "open";
                selection = "cover_a";
                begin = "cover_axis";
                end = "cover_axis_end";
                memory = 1;
                minValue = 0.2;
                maxValue = 0.8;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class cover_b {
                type = "rotation";
                source = "open";
                selection = "cover_b";
                begin = "cover_axis";
                end = "cover_axis_end";
                memory = 1;
                minValue = 0.2;
                maxValue = 0.8;
                angle0 = 0;
                angle1 = 3.14159;
            };
            class spine_a {
                type = "rotation";
                source = "open";
                selection = "spine_a";
                begin = "spine_a_axis";
                end = "spine_a_axis_end";
                memory = 1;
                minValue = 0.2;
                maxValue = 0.9;
                angle0 = 0;
                angle1 = 1.5708;
            };
            class spine_b {
                type = "rotation";
                source = "open";
                selection = "spine_b";
                begin = "spine_b_axis";
                end = "spine_b_axis_end";
                memory = 1;
                minValue = 0.2;
                maxValue = 0.9;
                angle0 = 0;
                angle1 = 1.5708;
            };
            class leaf {
                type = "rotation";
                source = "open";
                selection = "leaf";
                begin = "leaf_axis";
                end = "leaf_axis_end";
                memory = 1;
                minValue = 0.35;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.14159;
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
            class strap_hide {
                type = "hide";
                source = "hide_a";
                selection = "strap";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class strap_side_hide {
                type = "hide";
                source = "hide_a";
                selection = "strap_side";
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
            class band_hide {
                type = "hide";
                source = "hide_b";
                selection = "band";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class fixed_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "fixed_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
