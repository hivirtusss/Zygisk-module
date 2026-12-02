.class Lcom/floatingmenu/MenuLoader$22;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Ljava/lang/reflect/InvocationHandler;


# instance fields
.field final synthetic val$originalConnBinder:Landroid/os/IBinder;


# direct methods
.method public constructor <init>(Landroid/os/IBinder;)V
    .registers 2

    iput-object p1, p0, Lcom/floatingmenu/MenuLoader$22;->val$originalConnBinder:Landroid/os/IBinder;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public invoke(Ljava/lang/Object;Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;
    .registers 6

    invoke-virtual {p2}, Ljava/lang/reflect/Method;->getName()Ljava/lang/String;

    move-result-object p1

    const-string v0, "queryLocalInterface"

    invoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result p1

    if-eqz p1, :cond_21

    :try_start_c
    const-string p1, "android.net.IConnectivityManager"

    invoke-static {p1}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object p1

    iget-object v0, p0, Lcom/floatingmenu/MenuLoader$22;->val$originalConnBinder:Landroid/os/IBinder;

    invoke-static {v0, p1}, Lcom/floatingmenu/NetMockHooks;->createIConnectivityProxy(Landroid/os/IBinder;Ljava/lang/Class;)Ljava/lang/Object;

    move-result-object p1
    :try_end_18
    .catchall {:try_start_c .. :try_end_18} :catchall_19

    return-object p1

    :catchall_19
    move-exception p1

    const-string v0, "ZygiskMenu @Hivirtus"

    const-string v1, "Failed to create IConnectivityManager proxy"

    invoke-static {v0, v1, p1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    :cond_21
    :try_start_21
    iget-object p1, p0, Lcom/floatingmenu/MenuLoader$22;->val$originalConnBinder:Landroid/os/IBinder;

    invoke-virtual {p2, p1, p3}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1
    :try_end_27
    .catch Ljava/lang/reflect/InvocationTargetException; {:try_start_21 .. :try_end_27} :catch_28

    return-object p1

    :catch_28
    move-exception p1

    const-string v0, "ZygiskMenu @Hivirtus"

    const-string v1, "Connectivity binder proxy invoke failed (ignored)"

    invoke-static {v0, v1, p1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    const/4 p1, 0x0

    return-object p1
.end method
