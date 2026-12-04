.class Lcom/floatingmenu/MenuLoader$23;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Ljava/lang/reflect/InvocationHandler;


# instance fields
.field final synthetic val$realConn:Ljava/lang/Object;


# direct methods
.method public constructor <init>(Ljava/lang/Object;)V
    .registers 2

    iput-object p1, p0, Lcom/floatingmenu/MenuLoader$23;->val$realConn:Ljava/lang/Object;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method private invokeReal(Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;
    .registers 5

    :try_start_0
    iget-object v0, p0, Lcom/floatingmenu/MenuLoader$23;->val$realConn:Ljava/lang/Object;

    invoke-virtual {p1, v0, p2}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1
    :try_end_6
    .catch Ljava/lang/reflect/InvocationTargetException; {:try_start_0 .. :try_end_6} :catch_7
    .catchall {:try_start_0 .. :try_end_6} :catchall_15

    return-object p1

    :catch_7
    move-exception p1

    invoke-virtual {p1}, Ljava/lang/reflect/InvocationTargetException;->getTargetException()Ljava/lang/Throwable;

    move-result-object p1

    const-string p2, "ZygiskMenu @Hivirtus"

    const-string v0, "IConnectivity proxy passthrough error"

    invoke-static {p2, v0, p1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    const/4 p1, 0x0

    return-object p1

    :catchall_15
    move-exception p1

    const-string p2, "ZygiskMenu @Hivirtus"

    const-string v0, "IConnectivity proxy passthrough error"

    invoke-static {p2, v0, p1}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    const/4 p1, 0x0

    return-object p1
.end method


# virtual methods
.method public invoke(Ljava/lang/Object;Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;
    .registers 6

    invoke-virtual {p2}, Ljava/lang/reflect/Method;->getName()Ljava/lang/String;

    move-result-object p1

    const-string v0, "asBinder"

    invoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_16

    sget-object v0, Lcom/floatingmenu/MenuLoader;->sIConnectivityBinderProxy:Landroid/os/IBinder;

    if-eqz v0, :cond_11

    return-object v0

    :cond_11
    invoke-direct {p0, p2, p3}, Lcom/floatingmenu/MenuLoader$23;->invokeReal(Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1

    return-object p1

    :cond_16
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z

    move-result v0

    if-nez v0, :cond_21

    invoke-direct {p0, p2, p3}, Lcom/floatingmenu/MenuLoader$23;->invokeReal(Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1

    return-object p1

    :cond_21
    const-string v0, "ZygiskMenu @Hivirtus"

    :try_start_23
    const-string v1, "getActiveNetworkInfo"

    invoke-virtual {v1, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_37

    const-string p1, "Intercepted getActiveNetworkInfo, returning MOBILE CONNECTED"

    invoke-static {v0, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/floatingmenu/NetMockHooks;->createMockActiveNetworkInfo()Landroid/net/NetworkInfo;

    move-result-object p1

    if-eqz p1, :cond_5f

    return-object p1

    :cond_37
    const-string v1, "getNetworkCapabilities"

    invoke-virtual {v1, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_4b

    const-string p1, "Intercepted getNetworkCapabilities, returning CELLULAR"

    invoke-static {v0, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/floatingmenu/NetMockHooks;->createMockNetworkCapabilities()Landroid/net/NetworkCapabilities;

    move-result-object p1

    if-eqz p1, :cond_5f

    return-object p1

    :cond_4b
    const-string v1, "getNetworkInfo"

    invoke-virtual {v1, p1}, Ljava/lang/String;->startsWith(Ljava/lang/Object;)Z

    move-result p1

    if-eqz p1, :cond_5f

    const-string p1, "Intercepted getNetworkInfo*, returning MOBILE CONNECTED"

    invoke-static {v0, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/floatingmenu/NetMockHooks;->createMockActiveNetworkInfo()Landroid/net/NetworkInfo;

    move-result-object p1

    if-eqz p1, :cond_5f

    return-object p1
    :try_end_5f
    .catchall {:try_start_23 .. :try_end_5f} :catchall_5f

    :catchall_5f
    :cond_5f
    invoke-direct {p0, p2, p3}, Lcom/floatingmenu/MenuLoader$23;->invokeReal(Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1

    return-object p1
.end method
