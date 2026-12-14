using UnrealBuildTool;

public class ColdBloodTarget : TargetRules
{
    public ColdBloodTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("ColdBlood");
    }
}
