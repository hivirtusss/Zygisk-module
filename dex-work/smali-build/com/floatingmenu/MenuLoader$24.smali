.class Lcom/floatingmenu/MenuLoader$24;
.super Ljava/lang/Object;
.source "SourceFile"
.implements Ljava/lang/Runnable;
.method public constructor <init>()V
    .registers 1
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method
.method public run()V
    .registers 4
    const-string v0, "ZygiskMenu @Hivirtus"
    :try_start_2
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z
    move-result v1
    if-nez v1, :cond_a
    return-void
    :cond_a
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->applyConnectivityHooks()V
    :try_end_d
    .catchall {:try_start_2 .. :try_end_d} :catchall_e
    return-void
    :catchall_e
    move-exception v1
    invoke-static {v0, v1}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/Throwable;)I
    return-void
.end method
