using UnrealBuildTool;

public class VoxShow : ModuleRules
{
	public VoxShow(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Json", "NetCore",
			"OnlineSubsystem", "EnhancedInput", "InputCore" });

		// Rete (sessioni e lobby di Steam), impostazioni delle mappe e il menu di prova in Slate. La voce spaziale
		// (compito 004): Resonance Audio come spazializzatore e riverbero, e le impostazioni dei plugin audio.
		PrivateDependencyModuleNames.AddRange(new string[] { "OnlineSubsystemUtils", "EngineSettings", "Slate",
			"SlateCore", "ResonanceAudio", "AudioExtensions", "AudioMixer", "CoreOnline" });
	}
}
