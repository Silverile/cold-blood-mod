using UnrealBuildTool;

public class ColdBloodTarget : TargetRules
{
    public ColdBloodTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Game;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_6;
        ExtraModuleNames.Add("ColdBlood");
    }
}
