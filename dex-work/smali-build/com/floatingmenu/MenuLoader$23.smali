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


# virtual methods
.method public invoke(Ljava/lang/Object;Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;
    .registers 7

    invoke-virtual {p2}, Ljava/lang/reflect/Method;->getName()Ljava/lang/String;

    move-result-object p1

    const-string v0, "asBinder"

    invoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    const-string v1, "ZygiskMenu @Hivirtus"

    if-eqz v0, :cond_15

    sget-object p1, Lcom/floatingmenu/MenuLoader;->sIConnectivityBinderProxy:Landroid/os/IBinder;

    return-object p1

    :cond_15
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z

    move-result v0

    if-nez v0, :cond_2d

    :try_start_19
    iget-object p1, p0, Lcom/floatingmenu/MenuLoader$23;->val$realConn:Ljava/lang/Object;

    invoke-virtual {p2, p1, p3}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1
    :try_end_1f
    .catch Ljava/lang/reflect/InvocationTargetException; {:try_start_19 .. :try_end_1f} :catch_20

    return-object p1

    :catch_20
    move-exception p1

    invoke-virtual {p1}, Ljava/lang/reflect/InvocationTargetException;->getTargetException()Ljava/lang/Throwable;

    move-result-object p1

    throw p1

    :cond_2d
    :try_start_2d
    const-string v0, "getActiveNetworkInfo"

    invoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_40

    const-string p1, "Intercepted getActiveNetworkInfo, returning MOBILE CONNECTED"

    invoke-static {v1, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/floatingmenu/NetMockHooks;->createMockActiveNetworkInfo()Landroid/net/NetworkInfo;

    move-result-object p1

    if-eqz p1, :cond_65

    return-object p1

    :cond_40
    const-string v0, "getNetworkCapabilities"

    invoke-virtual {v0, p1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_53

    const-string p1, "Intercepted getNetworkCapabilities, returning CELLULAR"

    invoke-static {v1, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/floatingmenu/NetMockHooks;->createMockNetworkCapabilities()Landroid/net/NetworkCapabilities;

    move-result-object p1

    if-eqz p1, :cond_65

    return-object p1

    :cond_53
    const-string v0, "getNetworkInfo"

    invoke-virtual {v0, p1}, Ljava/lang/String;->startsWith(Ljava/lang/Object;)Z

    move-result v0

    if-eqz v0, :cond_65

    const-string p1, "Intercepted getNetworkInfo*, returning MOBILE CONNECTED"

    invoke-static {v1, p1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {}, Lcom/floatingmenu/NetMockHooks;->createMockActiveNetworkInfo()Landroid/net/NetworkInfo;

    move-result-object p1

    if-eqz p1, :cond_65

    return-object p1

    :cond_65
    iget-object p1, p0, Lcom/floatingmenu/MenuLoader$23;->val$realConn:Ljava/lang/Object;

    invoke-virtual {p2, p1, p3}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1
    :try_end_6b
    .catchall {:try_start_2d .. :try_end_6b} :catchall_6c

    return-object p1

    :catchall_6c
    move-exception v0

    :try_start_6d
    iget-object p1, p0, Lcom/floatingmenu/MenuLoader$23;->val$realConn:Ljava/lang/Object;

    invoke-virtual {p2, p1, p3}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object p1
    :try_end_73
    .catch Ljava/lang/reflect/InvocationTargetException; {:try_start_6d .. :try_end_73} :catch_74

    return-object p1

    :catch_74
    move-exception p1

    invoke-virtual {p1}, Ljava/lang/reflect/InvocationTargetException;->getTargetException()Ljava/lang/Throwable;

    move-result-object p1

    throw p1
.end method