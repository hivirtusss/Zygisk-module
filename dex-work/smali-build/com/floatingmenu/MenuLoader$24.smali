.class Lcom/floatingmenu/MenuLoader$24;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Ljava/lang/Runnable;


# direct methods
.method public constructor <init>()V
    .registers 1

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public run()V
    .registers 4

    const-string v0, "ZygiskMenu @Hivirtus"

    :try_start_2
    sget-boolean v1, Lcom/floatingmenu/MenuLoader;->sIsTargetPackage:Z

    if-nez v1, :cond_10

    const-string v1, "Deferred connectivity hooks skipped (not a target package)"

    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_10
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z

    move-result v1

    if-nez v1, :cond_1c

    const-string v1, "Deferred connectivity hooks skipped (net mock off)"

    invoke-static {v0, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-void

    :cond_1c
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->applyConnectivityHooks()V
    :try_end_13
    .catchall {:try_start_2 .. :try_end_13} :catchall_14

    return-void

    :catchall_14
    move-exception v1

    const-string v2, "Deferred connectivity hooks failed (ignored)"

    invoke-static {v0, v2, v1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    return-void
.end method