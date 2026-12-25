using UnrealBuildTool;
public class WTCRebuildTarget : TargetRules
{
	public WTCRebuildTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V5;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
		ExtraModuleNames.Add("WTCRebuild");
	}
}
