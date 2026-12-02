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
    .registers 2

    :try_start_0
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z

    move-result v0

    if-eqz v0, :cond_9

    invoke-static {}, Lcom/floatingmenu/MenuLoader;->applyConnectivityHooks()V
    :try_end_9
    .catchall {:try_start_0 .. :try_end_9} :catchall_a

    :cond_9
    return-void

    :catchall_a
    return-void
.end method
