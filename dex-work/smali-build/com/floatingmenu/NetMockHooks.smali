.class public Lcom/floatingmenu/NetMockHooks;
.super Ljava/lang/Object;
.source "SourceFile"


# direct methods
.method public constructor <init>()V
    .registers 1

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static createIConnectivityProxy(Landroid/os/IBinder;Ljava/lang/Class;)Ljava/lang/Object;
    .registers 9

    const/4 v0, 0x0

    :try_start_1
    const-string v1, "android.net.IConnectivityManager$Stub"

    invoke-static {v1}, Ljava/lang/Class;->forName(Ljava/lang/String;)Ljava/lang/Class;

    move-result-object v1

    const-string v2, "asInterface"

    const/4 v3, 0x1

    new-array v4, v3, [Ljava/lang/Class;

    const-class v5, Landroid/os/IBinder;

    const/4 v6, 0x0

    aput-object v5, v4, v6

    invoke-virtual {v1, v2, v4}, Ljava/lang/Class;->getDeclaredMethod(Ljava/lang/String;[Ljava/lang/Class;)Ljava/lang/reflect/Method;

    move-result-object v1

    invoke-virtual {v1, v3}, Ljava/lang/reflect/AccessibleObject;->setAccessible(Z)V

    new-array v2, v3, [Ljava/lang/Object;

    aput-object p0, v2, v6

    invoke-virtual {v1, v0, v2}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p0

    invoke-virtual {p1}, Ljava/lang/Class;->getClassLoader()Ljava/lang/ClassLoader;

    move-result-object v1

    const/4 v2, 0x2

    new-array v2, v2, [Ljava/lang/Class;

    aput-object p1, v2, v6

    const-class p1, Landroid/os/IInterface;

    aput-object p1, v2, v3

    new-instance p1, Lcom/floatingmenu/MenuLoader$23;

    invoke-direct {p1, p0}, Lcom/floatingmenu/MenuLoader$23;-><init>(Ljava/lang/Object;)V

    invoke-static {v1, v2, p1}, Ljava/lang/reflect/Proxy;->newProxyInstance(Ljava/lang/ClassLoader;[Ljava/lang/Class;Ljava/lang/reflect/InvocationHandler;)Ljava/lang/Object;

    move-result-object p0
    :try_end_36
    .catchall {:try_start_1 .. :try_end_36} :catchall_37

    return-object p0

    :catchall_37
    move-exception p0

    const-string p1, "ZygiskMenu @Hivirtus"

    const-string v1, "Failed to build IConnectivityManager dynamic proxy"

    invoke-static {p1, v1, p0}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    return-object v0
.end method

.method public static createMockActiveNetworkInfo()Landroid/net/NetworkInfo;
    .registers 6

    :try_start_0
    new-instance v0, Landroid/net/NetworkInfo;

    const/4 v1, 0x0

    const-string v2, "MOBILE"

    const-string v3, "LTE"

    invoke-direct {v0, v1, v1, v2, v3}, Landroid/net/NetworkInfo;-><init>(IILjava/lang/String;Ljava/lang/String;)V

    const/4 v1, 0x1

    invoke-virtual {v0, v1}, Landroid/net/NetworkInfo;->setIsAvailable(Z)V

    sget-object v1, Landroid/net/NetworkInfo$DetailedState;->CONNECTED:Landroid/net/NetworkInfo$DetailedState;

    const/4 v2, 0x0

    invoke-virtual {v0, v1, v2, v2}, Landroid/net/NetworkInfo;->setDetailedState(Landroid/net/NetworkInfo$DetailedState;Ljava/lang/String;Ljava/lang/String;)V
    :try_end_14
    .catchall {:try_start_0 .. :try_end_14} :catchall_15

    return-object v0

    :catchall_15
    const/4 v0, 0x0

    return-object v0
.end method

.method public static createMockNetworkCapabilities()Landroid/net/NetworkCapabilities;
    .registers 4

    :try_start_0
    new-instance v0, Landroid/net/NetworkCapabilities;

    invoke-direct {v0}, Landroid/net/NetworkCapabilities;-><init>()V

    const/4 v1, 0x0

    invoke-virtual {v0, v1}, Landroid/net/NetworkCapabilities;->addTransportType(I)Z

    const/16 v1, 0xc

    invoke-virtual {v0, v1}, Landroid/net/NetworkCapabilities;->addCapability(I)Z

    const/16 v1, 0x10

    invoke-virtual {v0, v1}, Landroid/net/NetworkCapabilities;->addCapability(I)Z
    :try_end_13
    .catchall {:try_start_0 .. :try_end_13} :catchall_14

    return-object v0

    :catchall_14
    const/4 v0, 0x0

    return-object v0
.end method
