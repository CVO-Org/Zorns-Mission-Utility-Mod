    class clipboard: Default {
        skeletonName = "mum_intel_props_clipboard_skeleton";
        sections[] = {"camo", "pages", "text_1", "drawing"};
        class Animations {
            class form_a_0 {
                type = "rotation";
                source = "open";
                selection = "form_a";
                begin = "form_a_axis";
                end = "form_a_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.18159;
            };
            class form_b_0 {
                type = "rotation";
                source = "open";
                selection = "form_b";
                begin = "form_b_axis";
                end = "form_b_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.21659;
            };
            class board_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "board_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class clip_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "clip_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class form_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "form_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class board_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "board_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class clip_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "clip_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class form_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "form_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
