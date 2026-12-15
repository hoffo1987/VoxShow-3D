using UnrealBuildTool;

// I test automatici del gioco. Modulo solo per l'editor: i test girano con Tools/test.ps1.
public class VoxShowTests : ModuleRules
{
	public VoxShowTests(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

		PrivateDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Json", "NetCore", "OnlineSubsystem", "VoxShow",
			"MeshDescription", "StaticMeshDescription" });
	}
}
