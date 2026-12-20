#pragma once

#include "CoreMinimal.h"
#include "Engine/PrimaryDataAsset.h"
#include "SFFishSpeciesData.generated.h"

class UStaticMesh;
class USkeletalMesh;
class UAnimSequence;

UENUM(BlueprintType)
enum class ESFWaterbodyType : uint8
{
    SmallLake UMETA(DisplayName="Small lake"),
    OxbowLake UMETA(DisplayName="Oxbow lake"),
    River UMETA(DisplayName="River"),
    LargeRiver UMETA(DisplayName="Large river"),
    Reservoir UMETA(DisplayName="Reservoir")
};

UENUM(BlueprintType)
enum class ESFFishRarity : uint8
{
    Common UMETA(DisplayName="Common"),
    Uncommon UMETA(DisplayName="Uncommon"),
    Rare UMETA(DisplayName="Rare"),
    Trophy UMETA(DisplayName="Trophy"),
    Protected UMETA(DisplayName="Protected")
};

UCLASS(BlueprintType)
class SIBERIANFISHING_API USFFishSpeciesData : public UPrimaryDataAsset
{
    GENERATED_BODY()

public:
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Fish")
    FName SpeciesId = NAME_None;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Fish")
    FText DisplayName;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Fish")
    FText ScientificName;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Fish")
    FText Description;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Habitat")
    TArray<ESFWaterbodyType> ValidHabitats;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Habitat")
    ESFFishRarity Rarity = ESFFishRarity::Common;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Catch", meta=(ClampMin="1.0"))
    float MinLengthCm = 10.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Catch", meta=(ClampMin="1.0"))
    float MaxLengthCm = 30.0f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Catch", meta=(ClampMin="0.01"))
    float MinWeightKg = 0.05f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Catch", meta=(ClampMin="0.01"))
    float MaxWeightKg = 0.5f;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Visual")
    TSoftObjectPtr<UStaticMesh> StaticFishMesh;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Visual")
    TSoftObjectPtr<USkeletalMesh> SkeletalFishMesh;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Visual")
    TSoftObjectPtr<UAnimSequence> SwimAnimation;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Economy", meta=(ClampMin="0"))
    int32 BasePricePerKg = 0;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category="Rules")
    bool bProtectedSpecies = false;
};