    class note: Default {
        skeletonName = "mum_intel_props_note_skeleton";
        sections[] = {"pages", "text_1", "text_2", "drawing"};
        class Animations {
            class sheet_a_top_0 {
                type = "rotation";
                source = "open";
                selection = "sheet_a_top";
                begin = "fold_axis";
                end = "fold_axis_end";
                memory = 1;
                minValue = 0;
                maxValue = 1;
                angle0 = 0;
                angle1 = 3.07;
            };
            class sheet_a_hide {
                type = "hide";
                source = "hide_a";
                selection = "sheet_a";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class sheet_a_top_hide {
                type = "hide";
                source = "hide_a";
                selection = "sheet_a_top";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
            class sheet_b_hide {
                type = "hide";
                source = "hide_b";
                selection = "sheet_b";
                minValue = 0;
                maxValue = 1;
                hideValue = 0.5;
            };
        };
    };
