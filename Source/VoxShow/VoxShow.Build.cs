using UnrealBuildTool;

public class VoxShow : ModuleRules
{
	public VoxShow(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Json", "NetCore",
			"OnlineSubsystem", "EnhancedInput", "InputCore" });

		// Rete (sessioni e lobby di Steam), impostazioni delle mappe e il menu di prova in Slate.
		PrivateDependencyModuleNames.AddRange(new string[] { "OnlineSubsystemUtils", "EngineSettings", "Slate",
			"SlateCore" });
	}
}
