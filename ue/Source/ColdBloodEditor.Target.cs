using UnrealBuildTool;

public class ColdBloodEditorTarget : TargetRules
{
    public ColdBloodEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("ColdBlood");
    }
}
