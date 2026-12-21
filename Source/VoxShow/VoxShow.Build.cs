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
			"SlateCore", "ResonanceAudio", "AudioExtensions", "CoreOnline", "PhysicsCore", "ProceduralMeshComponent",
			"AnimationCore", "RenderCore", "RHI", "SignificanceManager" });

		// Lo schermo della scena (compito 009): il lettore video di Unreal e il suono calcolato da noi. AudioMixer serve
		// anche alla voce spaziale.
		PublicDependencyModuleNames.AddRange(new string[] { "MediaAssets", "AudioMixer" });

		// La take (compito 010): il microfono a 48 kHz, fuori dalla chat vocale. Il plugin AudioCapture porta il
		// microfono di Windows (WASAPI).
		PrivateDependencyModuleNames.Add("AudioCaptureCore");

		// Il computer della stanza (compito 026): lo schermo nel mondo e il puntatore che ci clicca sopra.
		PrivateDependencyModuleNames.Add("UMG");
		if (Target.bBuildEditor)
		{
			PrivateDependencyModuleNames.AddRange(new string[] { "MeshDescription", "StaticMeshDescription" });
		}

		// Copione in Courier Prime e licenza. Slate legge i file anche dal pacchetto.
		RuntimeDependencies.Add("$(ProjectDir)/Content/VoxShow/Interfaccia/Fonts/*", StagedFileType.UFS);
	}
}
