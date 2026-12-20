#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "../Fish/SFFishSpeciesData.h"
#include "SFFishingComponent.generated.h"

UENUM(BlueprintType)
enum class ESFFishingState : uint8
{
    Idle UMETA(DisplayName="Idle"),
    Prepared UMETA(DisplayName="Prepared"),
    WaitingForBite UMETA(DisplayName="Waiting for bite"),
    Bite UMETA(DisplayName="Bite"),
    Fighting UMETA(DisplayName="Fighting fish"),
    Landed UMETA(DisplayName="Fish landed"),
    Escaped UMETA(DisplayName="Fish escaped")
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FSFFishingStateChanged, ESFFishingState, NewState);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_ThreeParams(FSFFishLanded, USFFishSpeciesData*, Species, float, LengthCm, float, WeightKg);

UCLASS(ClassGroup=(Fishing), meta=(BlueprintSpawnableComponent))
class SIBERIANFISHING_API USFFishingComponent : public UActorComponent
{
    GENERATED_BODY()

public:
    USFFishingComponent();

    UPROPERTY(BlueprintAssignable, Category="Fishing|Events")
    FSFFishingStateChanged OnStateChanged;

    UPROPERTY(BlueprintAssignable, Category="Fishing|Events")
    FSFFishLanded OnFishLanded;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Fishing|State")
    ESFFishingState State = ESFFishingState::Idle;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Fishing|State")
    float LineTension = 0.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Fishing|State")
    float FightProgress = 0.0f;

    UFUNCTION(BlueprintCallable, Category="Fishing")
    bool PrepareFishing(ESFWaterbodyType WaterbodyType);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    bool SetBait(FName BaitId);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    bool SetTargetSpecies(USFFishSpeciesData* Species);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    bool LowerLine(float DepthMeters);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    bool ReportBite(float FishStrength);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    bool SetHook(float HookQuality);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    void Reel(float ReelInput, float DeltaSeconds);

    UFUNCTION(BlueprintCallable, Category="Fishing")
    void ResetFishing();

private:
    UPROPERTY()
    FName CurrentBaitId = NAME_None;

    UPROPERTY()
    TObjectPtr<USFFishSpeciesData> TargetSpecies = nullptr;

    float CurrentDepthMeters = 0.0f;
    ESFWaterbodyType CurrentWaterbodyType = ESFWaterbodyType::SmallLake;
    float FishStrength = 0.5f;

    void SetState(ESFFishingState NewState);
    void CompleteCatch();
    void EscapeFish();
};