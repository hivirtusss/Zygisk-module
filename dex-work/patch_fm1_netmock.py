#!/usr/bin/env python3
"""Patch mono FloatingMenu$1: add net mock switches under SIM1/SIM2 toggles."""

from pathlib import Path

SRC = Path("/tmp/mono-clean-smali/com/floatingmenu/FloatingMenu$1.smali")
DST = Path("/agent/repos/Zygisk-module/dex-work/smali-build/com/floatingmenu/FloatingMenu$1.smali")

text = SRC.read_text()
if ".field switchMockData" not in text:
    text = text.replace(
        ".field final synthetic val$activity:Landroid/app/Activity;\n",
        ".field switchMockData:Landroid/widget/Switch;\n\n"
        ".field switchSim2NetMock:Landroid/widget/Switch;\n\n"
        ".field final synthetic val$activity:Landroid/app/Activity;\n",
    )

SIM1_NET = """
    new-instance v0, Landroid/widget/Switch;

    iget-object v1, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    invoke-direct {v0, v1}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->q(Landroid/widget/Switch;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->m(Landroid/widget/Switch;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->n(Landroid/widget/Switch;)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v3, -0x1

    const/4 v4, -0x2

    invoke-direct {v1, v3, v4}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    iget-object v3, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    const/high16 v4, 0x41000000    # 8.0f

    invoke-static {v3, v4}, Lcom/floatingmenu/FloatingMenu;->access$000(Landroid/content/Context;F)I

    move-result v3

    iput v3, v1, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    invoke-static {v0, v1}, Lcom/floatingmenu/b;->f(Landroid/widget/Switch;Landroid/widget/LinearLayout$LayoutParams;)V

    invoke-virtual {v10, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    iput-object v0, v15, Lcom/floatingmenu/FloatingMenu$1;->switchMockData:Landroid/widget/Switch;

"""

SIM2_NET = """
    new-instance v0, Landroid/widget/Switch;

    iget-object v1, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    invoke-direct {v0, v1}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->r(Landroid/widget/Switch;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->m(Landroid/widget/Switch;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->n(Landroid/widget/Switch;)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v9, -0x1

    const/4 v14, -0x2

    invoke-direct {v1, v9, v14}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    iget-object v9, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    const/high16 v14, 0x41000000    # 8.0f

    invoke-static {v9, v14}, Lcom/floatingmenu/FloatingMenu;->access$000(Landroid/content/Context;F)I

    move-result v9

    iput v9, v1, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    invoke-static {v0, v1}, Lcom/floatingmenu/b;->f(Landroid/widget/Switch;Landroid/widget/LinearLayout$LayoutParams;)V

    invoke-virtual {v10, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    iput-object v0, v15, Lcom/floatingmenu/FloatingMenu$1;->switchSim2NetMock:Landroid/widget/Switch;

"""

needle1 = """    invoke-virtual {v10, v5}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    new-instance v6, Landroid/widget/LinearLayout;"""
if needle1 not in text:
    raise SystemExit("SIM1 anchor not found")
text = text.replace(needle1, "    invoke-virtual {v10, v5}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V\n" + SIM1_NET + "\n    new-instance v6, Landroid/widget/LinearLayout;", 1)

needle2 = """    invoke-virtual {v10, v12}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    new-instance v13, Landroid/widget/LinearLayout;"""
if needle2 not in text:
    raise SystemExit("SIM2 anchor not found")
text = text.replace(needle2, "    invoke-virtual {v10, v12}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V\n" + SIM2_NET + "\n    new-instance v13, Landroid/widget/LinearLayout;", 1)

text = text.replace(
    """    :try_start_707
    invoke-direct/range {v1 .. v11}, Lcom/floatingmenu/FloatingMenu$1$3;-><init>(Lcom/floatingmenu/FloatingMenu$1;Landroid/widget/Switch;[Ljava/lang/String;Landroid/widget/EditText;Landroid/widget/Switch;[Ljava/lang/String;Landroid/widget/EditText;Landroid/widget/EditText;Landroid/widget/Switch;Landroid/widget/Switch;)V""",
    """    iget-object v12, p0, Lcom/floatingmenu/FloatingMenu$1;->switchMockData:Landroid/widget/Switch;

    :try_start_707
    invoke-direct/range {v1 .. v12}, Lcom/floatingmenu/FloatingMenu$1$3;-><init>(Lcom/floatingmenu/FloatingMenu$1;Landroid/widget/Switch;[Ljava/lang/String;Landroid/widget/EditText;Landroid/widget/Switch;[Ljava/lang/String;Landroid/widget/EditText;Landroid/widget/EditText;Landroid/widget/Switch;Landroid/widget/Switch;Landroid/widget/Switch;)V""",
)

# Keep mono FloatingMenu$1$4 constructor (net switches loaded via this$0 in $1$4$1).

DST.write_text(text)
print("Wrote", DST)