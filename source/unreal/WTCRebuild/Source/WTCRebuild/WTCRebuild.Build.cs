using UnrealBuildTool;
public class WTCRebuild : ModuleRules
{
	public WTCRebuild(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "RenderCore", "RHI", "Slate", "SlateCore", "Json", "WebSockets", "AudioMixer", "AudioExtensions", "ApplicationCore", "ImageCore" });
		PublicSystemLibraries.AddRange(new string[] { "mfplat.lib", "mfreadwrite.lib", "mfuuid.lib", "ole32.lib" }); // Windows' own audio decoder, for the player's song file
	}
}
