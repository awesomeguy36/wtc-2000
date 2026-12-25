#include "WTCTools.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpression.h"
bool UWTCTools::ConnectOffset(UMaterial* M, UMaterialExpression* E)
{
#if WITH_EDITOR
	if (M && E) if (auto* I = M->GetExpressionInputForProperty(MP_WorldPositionOffset)) { I->Connect(0, E); M->MarkPackageDirty(); return true; }
#endif
	return false;
}
