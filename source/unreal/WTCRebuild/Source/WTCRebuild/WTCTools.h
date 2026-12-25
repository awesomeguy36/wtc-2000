#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "WTCTools.generated.h"
/** Editor help for the import scripts: Python cannot reach the "move the surface" input of a material. */
UCLASS()
class UWTCTools : public UBlueprintFunctionLibrary { GENERATED_BODY()
public:
	UFUNCTION(BlueprintCallable, Category = "WTC") static bool ConnectOffset(class UMaterial* M, class UMaterialExpression* E);
};
