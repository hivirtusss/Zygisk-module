.class Lcom/floatingmenu/MenuLoader$18;
.super Ljava/lang/Object;
.source "SourceFile"

# interfaces
.implements Ljava/lang/reflect/InvocationHandler;


# instance fields
.field final synthetic val$realSub:Ljava/lang/Object;


# direct methods
.method public constructor <init>(Ljava/lang/Object;)V
    .registers 2

    iput-object p1, p0, Lcom/floatingmenu/MenuLoader$18;->val$realSub:Ljava/lang/Object;

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public invoke(Ljava/lang/Object;Ljava/lang/reflect/Method;[Ljava/lang/Object;)Ljava/lang/Object;
    .registers 21

    move-object/from16 v0, p3

    invoke-virtual/range {p2 .. p2}, Ljava/lang/reflect/Method;->getName()Ljava/lang/String;

    move-result-object v1

    const-string v2, "asBinder"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    const-string v3, "ZygiskMenu @Hivirtus"

    if-eqz v2, :cond_1a

    const-string v0, "Intercepted ISub asBinder(), returning sISubBinderProxy"

    invoke-static {v3, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    # getter for: Lcom/floatingmenu/MenuLoader;->sISubBinderProxy:Landroid/os/IBinder;
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->access$4100()Landroid/os/IBinder;

    move-result-object v0

    return-object v0

    :cond_1a
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->isSimNetMockActive()Z

    move-result v2

    if-nez v2, :cond_62

    const-string v2, "getDefaultDataSubId"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_40

    const-string v2, "getDefaultDataSubscriptionId"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_40

    const-string v2, "getActiveDataSubscriptionId"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-nez v2, :cond_40

    const-string v2, "getDefaultDataSubIdAsUser"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_62

    :cond_40
    invoke-static {}, Lcom/floatingmenu/MenuLoader;->resolveMockDataSubId()I

    move-result v0

    new-instance v2, Ljava/lang/StringBuilder;

    const-string v4, "Intercepted "

    invoke-direct {v2, v4}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v4, ", returning mock data subId "

    invoke-virtual {v2, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v2

    invoke-static {v3, v2}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v0

    return-object v0

    :cond_62
    sget-boolean v2, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z

    if-nez v2, :cond_6f

    sget-boolean v2, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z

    if-eqz v2, :cond_6b

    goto :goto_6f

    :cond_6b
    move-object/from16 v2, p0

    goto/16 :goto_1fe

    :cond_6f
    :goto_6f
    const-string v2, "getActiveSubscriptionInfoList"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    const-string v4, "840"

    const-string v5, "405"

    const-string v6, "Intercepted "

    const/4 v7, 0x3

    const/4 v8, 0x1

    const/4 v9, 0x0

    if-nez v2, :cond_88

    const-string v2, "getAllSubscriptionInfoList"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_8c

    :cond_88
    move-object/from16 v2, p0

    goto/16 :goto_20d

    :cond_8c
    const-string v2, "getActiveSubscriptionInfo"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_f0

    # invokes: Lcom/floatingmenu/MenuLoader;->getSubIdFromArgs([Ljava/lang/Object;)I
    invoke-static/range {p3 .. p3}, Lcom/floatingmenu/MenuLoader;->access$3300([Ljava/lang/Object;)I

    move-result v2

    # invokes: Lcom/floatingmenu/MenuLoader;->getSlotIndexFromSubId(I)I
    invoke-static {v2}, Lcom/floatingmenu/MenuLoader;->access$3400(I)I

    move-result v15

    if-ne v15, v8, :cond_a1

    sget-boolean v10, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z

    goto :goto_a3

    :cond_a1
    sget-boolean v10, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z

    :goto_a3
    if-eqz v10, :cond_6b

    if-ne v15, v8, :cond_ab

    sget-object v0, Lcom/floatingmenu/MenuLoader;->sSim2Number:Ljava/lang/String;

    :goto_a9
    move-object v12, v0

    goto :goto_ae

    :cond_ab
    sget-object v0, Lcom/floatingmenu/MenuLoader;->sSim1Number:Ljava/lang/String;

    goto :goto_a9

    :goto_ae
    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperator(I)Ljava/lang/String;
    invoke-static {v15}, Lcom/floatingmenu/MenuLoader;->access$4000(I)Ljava/lang/String;

    move-result-object v0

    if-eqz v0, :cond_b8

    invoke-virtual {v0, v9, v7}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v5

    :cond_b8
    move-object v14, v5

    if-eqz v0, :cond_bf

    invoke-virtual {v0, v7}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v4

    :cond_bf
    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperatorName(I)Ljava/lang/String;
    invoke-static {v15}, Lcom/floatingmenu/MenuLoader;->access$3900(I)Ljava/lang/String;

    move-result-object v13

    move v10, v2

    move v11, v15

    move v0, v15

    move-object v15, v4

    # invokes: Lcom/floatingmenu/MenuLoader;->createMockSubscriptionInfo(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    invoke-static/range {v10 .. v15}, Lcom/floatingmenu/MenuLoader;->access$4200(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v4

    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5, v6}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v5, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, " for subId "

    invoke-virtual {v5, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v5, v2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    const-string v1, ", slot "

    invoke-virtual {v5, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v5, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    const-string v0, ", returning mock info"

    invoke-virtual {v5, v0}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v3, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-object v4

    :cond_f0
    const-string v2, "getActiveSubscriptionInfoForSimSlotIndex"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_17e

    if-eqz v0, :cond_10a

    array-length v2, v0

    if-lez v2, :cond_10a

    aget-object v2, v0, v9

    instance-of v10, v2, Ljava/lang/Integer;

    if-eqz v10, :cond_10a

    check-cast v2, Ljava/lang/Integer;

    invoke-virtual {v2}, Ljava/lang/Integer;->intValue()I

    move-result v2

    goto :goto_10b

    :cond_10a
    const/4 v2, -0x1

    :goto_10b
    if-nez v2, :cond_145

    sget-boolean v10, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z

    if-eqz v10, :cond_145

    sget-object v13, Lcom/floatingmenu/MenuLoader;->sSim1Number:Ljava/lang/String;

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperator(I)Ljava/lang/String;
    invoke-static {v9}, Lcom/floatingmenu/MenuLoader;->access$4000(I)Ljava/lang/String;

    move-result-object v0

    if-eqz v0, :cond_11d

    invoke-virtual {v0, v9, v7}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v5

    :cond_11d
    move-object v15, v5

    if-eqz v0, :cond_124

    invoke-virtual {v0, v7}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v4

    :cond_124
    move-object/from16 v16, v4

    const/4 v11, 0x1

    const/4 v12, 0x0

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperatorName(I)Ljava/lang/String;
    invoke-static {v9}, Lcom/floatingmenu/MenuLoader;->access$3900(I)Ljava/lang/String;

    move-result-object v14

    # invokes: Lcom/floatingmenu/MenuLoader;->createMockSubscriptionInfo(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    invoke-static/range {v11 .. v16}, Lcom/floatingmenu/MenuLoader;->access$4200(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v6}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, " for slot 0, returning mock info"

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v3, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-object v0

    :cond_145
    if-ne v2, v8, :cond_6b

    sget-boolean v2, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z

    if-eqz v2, :cond_6b

    sget-object v12, Lcom/floatingmenu/MenuLoader;->sSim2Number:Ljava/lang/String;

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperator(I)Ljava/lang/String;
    invoke-static {v8}, Lcom/floatingmenu/MenuLoader;->access$4000(I)Ljava/lang/String;

    move-result-object v0

    if-eqz v0, :cond_157

    invoke-virtual {v0, v9, v7}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v5

    :cond_157
    move-object v14, v5

    if-eqz v0, :cond_15e

    invoke-virtual {v0, v7}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v4

    :cond_15e
    move-object v15, v4

    const/4 v10, 0x2

    const/4 v11, 0x1

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperatorName(I)Ljava/lang/String;
    invoke-static {v8}, Lcom/floatingmenu/MenuLoader;->access$3900(I)Ljava/lang/String;

    move-result-object v13

    # invokes: Lcom/floatingmenu/MenuLoader;->createMockSubscriptionInfo(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    invoke-static/range {v10 .. v15}, Lcom/floatingmenu/MenuLoader;->access$4200(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v0

    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v6}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, " for slot 1, returning mock info"

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v3, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-object v0

    :cond_17e
    const-string v2, "getActiveSubscriptionInfoCount"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_1aa

    sget-boolean v0, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z

    sget-boolean v2, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z

    if-eqz v2, :cond_18e

    add-int/lit8 v0, v0, 0x1

    :cond_18e
    new-instance v2, Ljava/lang/StringBuilder;

    invoke-direct {v2, v6}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, ", returning mock count: "

    invoke-virtual {v2, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v3, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    invoke-static {v0}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v0

    return-object v0

    :cond_1aa
    const-string v2, "getActiveSubIdList"

    invoke-virtual {v2, v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v2

    if-eqz v2, :cond_6b

    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    sget-boolean v2, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z

    if-eqz v2, :cond_1c2

    invoke-static {v8}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v2

    invoke-virtual {v0, v2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    :cond_1c2
    sget-boolean v2, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z

    if-eqz v2, :cond_1ce

    const/4 v2, 0x2

    invoke-static {v2}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v2

    invoke-virtual {v0, v2}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    :cond_1ce
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I

    move-result v2

    new-array v2, v2, [I

    :goto_1d4
    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I

    move-result v4

    if-ge v9, v4, :cond_1e9

    invoke-virtual {v0, v9}, Ljava/util/ArrayList;->get(I)Ljava/lang/Object;

    move-result-object v4

    check-cast v4, Ljava/lang/Integer;

    invoke-virtual {v4}, Ljava/lang/Integer;->intValue()I

    move-result v4

    aput v4, v2, v9

    add-int/lit8 v9, v9, 0x1

    goto :goto_1d4

    :cond_1e9
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0, v6}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, ", returning mock array"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v0

    invoke-static {v3, v0}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-object v2

    :goto_1fe
    :try_start_1fe
    iget-object v1, v2, Lcom/floatingmenu/MenuLoader$18;->val$realSub:Ljava/lang/Object;

    move-object/from16 v3, p2

    invoke-virtual {v3, v1, v0}, Ljava/lang/reflect/Method;->invoke(Ljava/lang/Object;[Ljava/lang/Object;)Ljava/lang/Object;

    move-result-object v0
    :try_end_206
    .catch Ljava/lang/reflect/InvocationTargetException; {:try_start_1fe .. :try_end_206} :catch_207

    return-object v0

    :catch_207
    move-exception v0

    invoke-virtual {v0}, Ljava/lang/reflect/InvocationTargetException;->getTargetException()Ljava/lang/Throwable;

    move-result-object v0

    throw v0

    :goto_20d
    new-instance v0, Ljava/util/ArrayList;

    invoke-direct {v0}, Ljava/util/ArrayList;-><init>()V

    sget-boolean v10, Lcom/floatingmenu/MenuLoader;->sSim1Enabled:Z

    if-eqz v10, :cond_23f

    sget-object v13, Lcom/floatingmenu/MenuLoader;->sSim1Number:Ljava/lang/String;

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperator(I)Ljava/lang/String;
    invoke-static {v9}, Lcom/floatingmenu/MenuLoader;->access$4000(I)Ljava/lang/String;

    move-result-object v10

    if-eqz v10, :cond_224

    invoke-virtual {v10, v9, v7}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v11

    move-object v15, v11

    goto :goto_225

    :cond_224
    move-object v15, v5

    :goto_225
    if-eqz v10, :cond_22e

    invoke-virtual {v10, v7}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v10

    move-object/from16 v16, v10

    goto :goto_230

    :cond_22e
    move-object/from16 v16, v4

    :goto_230
    const/4 v11, 0x1

    const/4 v12, 0x0

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperatorName(I)Ljava/lang/String;
    invoke-static {v9}, Lcom/floatingmenu/MenuLoader;->access$3900(I)Ljava/lang/String;

    move-result-object v14

    # invokes: Lcom/floatingmenu/MenuLoader;->createMockSubscriptionInfo(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    invoke-static/range {v11 .. v16}, Lcom/floatingmenu/MenuLoader;->access$4200(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v10

    if-eqz v10, :cond_23f

    invoke-virtual {v0, v10}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    :cond_23f
    sget-boolean v10, Lcom/floatingmenu/MenuLoader;->sSim2Enabled:Z

    if-eqz v10, :cond_267

    sget-object v13, Lcom/floatingmenu/MenuLoader;->sSim2Number:Ljava/lang/String;

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperator(I)Ljava/lang/String;
    invoke-static {v8}, Lcom/floatingmenu/MenuLoader;->access$4000(I)Ljava/lang/String;

    move-result-object v10

    if-eqz v10, :cond_24f

    invoke-virtual {v10, v9, v7}, Ljava/lang/String;->substring(II)Ljava/lang/String;

    move-result-object v5

    :cond_24f
    move-object v15, v5

    if-eqz v10, :cond_256

    invoke-virtual {v10, v7}, Ljava/lang/String;->substring(I)Ljava/lang/String;

    move-result-object v4

    :cond_256
    move-object/from16 v16, v4

    const/4 v11, 0x2

    const/4 v12, 0x1

    # invokes: Lcom/floatingmenu/MenuLoader;->getMockSimOperatorName(I)Ljava/lang/String;
    invoke-static {v8}, Lcom/floatingmenu/MenuLoader;->access$3900(I)Ljava/lang/String;

    move-result-object v14

    # invokes: Lcom/floatingmenu/MenuLoader;->createMockSubscriptionInfo(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;
    invoke-static/range {v11 .. v16}, Lcom/floatingmenu/MenuLoader;->access$4200(IILjava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/Object;

    move-result-object v4

    if-eqz v4, :cond_267

    invoke-virtual {v0, v4}, Ljava/util/ArrayList;->add(Ljava/lang/Object;)Z

    :cond_267
    new-instance v4, Ljava/lang/StringBuilder;

    invoke-direct {v4, v6}, Ljava/lang/StringBuilder;-><init>(Ljava/lang/String;)V

    invoke-virtual {v4, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    const-string v1, ", returning mock list with "

    invoke-virtual {v4, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/util/ArrayList;->size()I

    move-result v1

    invoke-virtual {v4, v1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    const-string v1, " items"

    invoke-virtual {v4, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v4}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    invoke-static {v3, v1}, Landroid/util/Log;->d(Ljava/lang/String;Ljava/lang/String;)I

    return-object v0
.end method
