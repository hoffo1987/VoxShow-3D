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

		// Lo schermo della scena (compito 009): il lettore video di Unreal e il suono calcolato da noi.
		PublicDependencyModuleNames.AddRange(new string[] { "MediaAssets", "AudioMixer" });
	}
}
