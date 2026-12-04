#!/usr/bin/env python3
"""Add sim mocking net 1/2 above 'I am not Developer' in v7 FloatingMenu$1."""

from pathlib import Path

SRC = Path("/tmp/v15-smali/com/floatingmenu/FloatingMenu$1.smali") if Path("/tmp/v15-smali/com/floatingmenu/FloatingMenu$1.smali").exists() else Path("/tmp/v7-smali/com/floatingmenu/FloatingMenu$1.smali")
DST = Path("/agent/repos/Zygisk-module/dex-work/smali-build/com/floatingmenu/FloatingMenu$1.smali")

text = SRC.read_text()
if ".field switchMockData" in text:
    # already patched in DST copy; re-read from SRC only
    pass

text = SRC.read_text()
if ".field switchMockData" not in text:
    text = text.replace(
        ".field final synthetic val$activity:Landroid/app/Activity;\n",
        ".field switchMockData:Landroid/widget/Switch;\n\n"
        ".field switchSim2NetMock:Landroid/widget/Switch;\n\n"
        ".field final synthetic val$activity:Landroid/app/Activity;\n",
    )

BEFORE_DEV = """    invoke-virtual {v10, v4}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    new-instance v3, Landroid/widget/Switch;

    iget-object v1, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    invoke-direct {v3, v1}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    invoke-static {v3}, Lcom/floatingmenu/b;->o(Landroid/widget/Switch;)V"""

NET_BLOCK = """    invoke-virtual {v10, v4}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    new-instance v0, Landroid/widget/Switch;

    iget-object v1, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    invoke-direct {v0, v1}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->q(Landroid/widget/Switch;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->m(Landroid/widget/Switch;)V

    invoke-static {v0}, Lcom/floatingmenu/b;->n(Landroid/widget/Switch;)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v2, -0x1

    const/4 v7, -0x2

    invoke-direct {v1, v2, v7}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    iget-object v2, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    const/high16 v7, 0x41200000    # 10.0f

    invoke-static {v2, v7}, Lcom/floatingmenu/FloatingMenu;->access$000(Landroid/content/Context;F)I

    move-result v2

    iput v2, v1, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    invoke-static {v0, v1}, Lcom/floatingmenu/b;->f(Landroid/widget/Switch;Landroid/widget/LinearLayout$LayoutParams;)V

    invoke-virtual {v10, v0}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    iput-object v0, v15, Lcom/floatingmenu/FloatingMenu$1;->switchMockData:Landroid/widget/Switch;

    new-instance v14, Landroid/widget/Switch;

    iget-object v1, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    invoke-direct {v14, v1}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    invoke-static {v14}, Lcom/floatingmenu/b;->r(Landroid/widget/Switch;)V

    invoke-static {v14}, Lcom/floatingmenu/b;->m(Landroid/widget/Switch;)V

    invoke-static {v14}, Lcom/floatingmenu/b;->n(Landroid/widget/Switch;)V

    new-instance v1, Landroid/widget/LinearLayout$LayoutParams;

    const/4 v2, -0x1

    const/4 v7, -0x2

    invoke-direct {v1, v2, v7}, Landroid/widget/LinearLayout$LayoutParams;-><init>(II)V

    iget-object v2, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    const/high16 v7, 0x41200000    # 10.0f

    invoke-static {v2, v7}, Lcom/floatingmenu/FloatingMenu;->access$000(Landroid/content/Context;F)I

    move-result v2

    iput v2, v1, Landroid/widget/LinearLayout$LayoutParams;->topMargin:I

    invoke-static {v14, v1}, Lcom/floatingmenu/b;->f(Landroid/widget/Switch;Landroid/widget/LinearLayout$LayoutParams;)V

    invoke-virtual {v10, v14}, Landroid/view/ViewGroup;->addView(Landroid/view/View;)V

    iput-object v14, v15, Lcom/floatingmenu/FloatingMenu$1;->switchSim2NetMock:Landroid/widget/Switch;

    new-instance v3, Landroid/widget/Switch;

    iget-object v1, v15, Lcom/floatingmenu/FloatingMenu$1;->val$activity:Landroid/app/Activity;

    invoke-direct {v3, v1}, Landroid/widget/Switch;-><init>(Landroid/content/Context;)V

    invoke-static {v3}, Lcom/floatingmenu/b;->o(Landroid/widget/Switch;)V"""

if BEFORE_DEV not in text:
    raise SystemExit("anchor before I am not Developer not found")
text = text.replace(BEFORE_DEV, NET_BLOCK, 1)

DST.write_text(text)
print("Wrote", DST)