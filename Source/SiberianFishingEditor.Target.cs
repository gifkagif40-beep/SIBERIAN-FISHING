using UnrealBuildTool;
using System.Collections.Generic;

public class SiberianFishingEditorTarget : TargetRules
{
    public SiberianFishingEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.V5;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_4;
        ExtraModuleNames.Add("SiberianFishing");
    }
}