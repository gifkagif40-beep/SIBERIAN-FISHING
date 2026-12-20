#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "SFSaveGameSubsystem.generated.h"

class USFFishingSaveGame;
class USFFishSpeciesData;

UCLASS()
class SIBERIANFISHING_API USFSaveGameSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;

    UFUNCTION(BlueprintCallable, Category="Save")
    bool SaveProgress();

    UFUNCTION(BlueprintCallable, Category="Save")
    bool LoadProgress();

    UFUNCTION(BlueprintCallable, Category="Save")
    bool RecordCatch(USFFishSpeciesData* Species, float LengthCm, float WeightKg, FName WaterbodyId);

    UFUNCTION(BlueprintPure, Category="Save")
    USFFishingSaveGame* GetSaveData() const;

private:
    UPROPERTY()
    TObjectPtr<USFFishingSaveGame> SaveData = nullptr;

    UPROPERTY()
    FString SaveSlotName = TEXT("SiberianFishing_Profile_01");

    int32 UserIndex = 0;

    void CreateFreshSave();
};