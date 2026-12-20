#include "SFFishingComponent.h"

#include "Math/UnrealMathUtility.h"

USFFishingComponent::USFFishingComponent()
{
    PrimaryComponentTick.bCanEverTick = false;
}

bool USFFishingComponent::PrepareFishing(ESFWaterbodyType WaterbodyType)
{
    if (State != ESFFishingState::Idle && State != ESFFishingState::Landed && State != ESFFishingState::Escaped)
    {
        return false;
    }

    CurrentBaitId = NAME_None;
    TargetSpecies = nullptr;
    CurrentDepthMeters = 0.0f;
    CurrentWaterbodyType = WaterbodyType;
    FishStrength = 0.5f;
    LineTension = 0.0f;
    FightProgress = 0.0f;
    SetState(ESFFishingState::Prepared);
    return true;
}

bool USFFishingComponent::SetBait(FName BaitId)
{
    if (State != ESFFishingState::Prepared || BaitId.IsNone())
    {
        return false;
    }

    CurrentBaitId = BaitId;
    return true;
}

bool USFFishingComponent::SetTargetSpecies(USFFishSpeciesData* Species)
{
    if (State != ESFFishingState::Prepared || !IsValid(Species) || Species->bProtectedSpecies || !Species->ValidHabitats.Contains(CurrentWaterbodyType))
    {
        return false;
    }

    TargetSpecies = Species;
    return true;
}

bool USFFishingComponent::LowerLine(float DepthMeters)
{
    if (State != ESFFishingState::Prepared || CurrentBaitId.IsNone() || DepthMeters <= 0.0f)
    {
        return false;
    }

    CurrentDepthMeters = DepthMeters;
    SetState(ESFFishingState::WaitingForBite);
    return true;
}

bool USFFishingComponent::ReportBite(float InFishStrength)
{
    if (State != ESFFishingState::WaitingForBite || !IsValid(TargetSpecies) || TargetSpecies->bProtectedSpecies)
    {
        return false;
    }

    FishStrength = FMath::Clamp(InFishStrength, 0.1f, 1.0f);
    SetState(ESFFishingState::Bite);
    return true;
}

bool USFFishingComponent::SetHook(float HookQuality)
{
    if (State != ESFFishingState::Bite)
    {
        return false;
    }

    if (HookQuality < 0.25f)
    {
        EscapeFish();
        return false;
    }

    LineTension = FMath::Clamp(HookQuality * 0.25f, 0.05f, 0.3f);
    FightProgress = 0.0f;
    SetState(ESFFishingState::Fighting);
    return true;
}

void USFFishingComponent::Reel(float ReelInput, float DeltaSeconds)
{
    if (State != ESFFishingState::Fighting || DeltaSeconds <= 0.0f)
    {
        return;
    }

    const float SafeReelInput = FMath::Clamp(ReelInput, 0.0f, 1.0f);
    const float LoadDelta = (FishStrength - SafeReelInput * 0.72f) * DeltaSeconds * 0.18f;
    LineTension = FMath::Clamp(LineTension + LoadDelta, 0.0f, 1.25f);

    const float ProgressDelta = (SafeReelInput * 0.42f - FishStrength * 0.10f) * DeltaSeconds;
    FightProgress = FMath::Clamp(FightProgress + ProgressDelta, 0.0f, 1.0f);

    if (LineTension >= 1.0f)
    {
        EscapeFish();
        return;
    }

    if (FightProgress >= 1.0f)
    {
        CompleteCatch();
    }
}

void USFFishingComponent::ResetFishing()
{
    CurrentBaitId = NAME_None;
    TargetSpecies = nullptr;
    CurrentDepthMeters = 0.0f;
    FishStrength = 0.5f;
    LineTension = 0.0f;
    FightProgress = 0.0f;
    SetState(ESFFishingState::Idle);
}

void USFFishingComponent::SetState(ESFFishingState NewState)
{
    if (State == NewState)
    {
        return;
    }

    State = NewState;
    OnStateChanged.Broadcast(State);
}

void USFFishingComponent::CompleteCatch()
{
    if (!IsValid(TargetSpecies) || TargetSpecies->bProtectedSpecies)
    {
        EscapeFish();
        return;
    }

    const float Length = FMath::FRandRange(TargetSpecies->MinLengthCm, TargetSpecies->MaxLengthCm);
    const float Weight = FMath::FRandRange(TargetSpecies->MinWeightKg, TargetSpecies->MaxWeightKg);
    SetState(ESFFishingState::Landed);
    OnFishLanded.Broadcast(TargetSpecies, Length, Weight);
}

void USFFishingComponent::EscapeFish()
{
    SetState(ESFFishingState::Escaped);
    LineTension = 0.0f;
    FightProgress = 0.0f;
}