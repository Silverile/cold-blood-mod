using UnrealBuildTool;

public class ColdBloodEditorTarget : TargetRules
{
    public ColdBloodEditorTarget(TargetInfo target) : base(target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_6;
        ExtraModuleNames.Add("ColdBlood");
    }
}
