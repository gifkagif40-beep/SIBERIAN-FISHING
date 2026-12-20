#pragma once

#include "CoreMinimal.h"
#include "GameFramework/SaveGame.h"
#include "../Fish/SFFishSpeciesData.h"
#include "SFFishingSaveGame.generated.h"

USTRUCT(BlueprintType)
struct FSFInventoryStack
{
    GENERATED_BODY()

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame)
    FName ItemId = NAME_None;

    UPROPERTY(EditAnywhere, BlueprintReadWrite, SaveGame, meta=(ClampMin="0"))
    int32 Quantity = 0;
};

USTRUCT(BlueprintType)
struct FSFCatchRecord
{
    GENERATED_BODY()

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame)
    TObjectPtr<USFFishSpeciesData> Species = nullptr;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame)
    float LengthCm = 0.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame)
    float WeightKg = 0.0f;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame)
    FName WaterbodyId = NAME_None;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame)
    FDateTime CaughtAtUtc;
};

UCLASS()
class SIBERIANFISHING_API USFFishingSaveGame : public USaveGame
{
    GENERATED_BODY()

public:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Save")
    int32 SaveVersion = 1;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Player")
    int32 PlayerLevel = 1;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Player")
    int64 Experience = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Economy")
    int64 Money = 0;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Inventory")
    TArray<FSFInventoryStack> Inventory;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Journal")
    TArray<FSFCatchRecord> CatchJournal;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="World")
    TArray<FName> UnlockedWaterbodies;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Player")
    FTransform LastPlayerTransform = FTransform::Identity;

    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, SaveGame, Category="Save")
    FDateTime LastSavedAtUtc;
};